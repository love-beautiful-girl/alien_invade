# -*- coding: utf-8 -*-
"""
连锁洗衣店管理系统 - 数据库管理模块

功能：
- 数据库连接池管理
- SQL 查询执行
- 事务管理
- ORM 支持
"""

import queue
import threading
import mysql.connector
from datetime import datetime
from typing import Any, Dict, List, Optional, Tuple
from contextlib import contextmanager

from config import DATABASE_CONFIG
from utils import LoggerUtils

# ==================== 数据库连接池 ====================

class DatabasePool:
    """
    数据库连接池
    
    特性：
    - 连接复用，减少开销
    - 自动连接回收
    - 连接健康检查
    - 支持连接超时设置
    """
    
    def __init__(self, config: Dict, pool_size: int = 10):
        """
        初始化连接池
        
        参数：
            config: 数据库配置
            pool_size: 连接池大小
        """
        self.pool = queue.Queue(maxsize=pool_size)
        self.config = config
        self.pool_size = pool_size
        self.lock = threading.Lock()
        self.logger = LoggerUtils.setup_logger('DatabasePool', log_file='logs/database.log')
        
        self._init_pool()
    
    def _init_pool(self):
        """
        初始化连接池中的所有连接
        """
        for i in range(self.pool_size):
            try:
                conn = mysql.connector.connect(
                    host=self.config['host'],
                    port=self.config['port'],
                    user=self.config['user'],
                    password=self.config['password'],
                    database=self.config['database'],
                    charset=self.config.get('charset', 'utf8mb4'),
                    autocommit=self.config.get('autocommit', False),
                )
                self.pool.put(conn, block=False)
            except Exception as e:
                self.logger.error(f'Failed to create connection {i}: {e}')
    
    def get_connection(self, timeout: int = 5) -> mysql.connector.MySQLConnection:
        """
        获取一个数据库连接
        
        参数：
            timeout: 超时时间（秒）
        
        返回：
            数据库连接对象
        """
        try:
            conn = self.pool.get(timeout=timeout)
            
            # 检查连接是否仍然有效
            if not conn.is_connected():
                self.logger.warning('Connection is not connected, creating new one')
                try:
                    conn = mysql.connector.connect(**self.config)
                except Exception as e:
                    self.logger.error(f'Failed to create new connection: {e}')
                    raise
            
            return conn
        
        except queue.Empty:
            self.logger.error('Connection pool exhausted')
            raise RuntimeError('Connection pool exhausted')
    
    def return_connection(self, conn: mysql.connector.MySQLConnection):
        """
        归还数据库连接
        
        参数：
            conn: 数据库连接对象
        """
        if conn and conn.is_connected():
            self.pool.put(conn, block=False)
    
    def close_all(self):
        """
        关闭所有连接
        """
        while not self.pool.empty():
            try:
                conn = self.pool.get_nowait()
                if conn.is_connected():
                    conn.close()
            except queue.Empty:
                break
        
        self.logger.info('All connections closed')

# ==================== 数据库管理器 ====================

class DatabaseManager:
    """
    数据库管理器
    
    功能：
    - 执行 SQL 查询
    - 事务管理
    - 数据映射（ORM）
    - 缓存支持
    """
    
    def __init__(self, config: Dict):
        """
        初始化数据库管理器
        
        参数：
            config: 数据库配置字典
        """
        self.pool = DatabasePool(config, pool_size=config.get('pool_size', 10))
        self.cache = {}  # 简单的内存缓存
        self.logger = LoggerUtils.setup_logger('DatabaseManager', log_file='logs/database.log')
    
    @contextmanager
    def get_connection(self):
        """
        上下文管理器：获取数据库连接
        
        使用方法：
            with db_manager.get_connection() as conn:
                cursor = conn.cursor()
        """
        conn = self.pool.get_connection()
        try:
            yield conn
        finally:
            self.pool.return_connection(conn)
    
    def execute_query(self, sql: str, params: Optional[Tuple] = None) -> List[Dict]:
        """
        执行查询语句
        
        参数：
            sql: SQL 查询语句
            params: 参数元组
        
        返回：
            查询结果列表（每行是字典）
        """
        conn = None
        try:
            conn = self.pool.get_connection()
            cursor = conn.cursor(dictionary=True)
            
            if params:
                cursor.execute(sql, params)
            else:
                cursor.execute(sql)
            
            results = cursor.fetchall()
            cursor.close()
            
            self.logger.debug(f'Query executed: {sql[:100]}... (rows: {len(results)})')
            return results
        
        except Exception as e:
            self.logger.error(f'Query failed: {e}\nSQL: {sql}')
            raise
        
        finally:
            if conn:
                self.pool.return_connection(conn)
    
    def execute_update(self, sql: str, params: Optional[Tuple] = None) -> int:
        """
        执行更新/插入/删除语句
        
        参数：
            sql: SQL 更新语句
            params: 参数元组
        
        返回：
            受影响的行数
        """
        conn = None
        try:
            conn = self.pool.get_connection()
            cursor = conn.cursor()
            
            if params:
                cursor.execute(sql, params)
            else:
                cursor.execute(sql)
            
            affected_rows = cursor.rowcount
            conn.commit()
            cursor.close()
            
            # 清除相关缓存
            self._invalidate_cache()
            
            self.logger.debug(f'Update executed: {sql[:100]}... (affected rows: {affected_rows})')
            return affected_rows
        
        except Exception as e:
            if conn:
                conn.rollback()
            self.logger.error(f'Update failed: {e}\nSQL: {sql}')
            raise
        
        finally:
            if conn:
                self.pool.return_connection(conn)
    
    def execute_transaction(self, operations: List[Tuple]) -> bool:
        """
        执行事务（多个操作）
        
        参数：
            operations: 操作列表，每个操作是 (sql, params) 元组
        
        返回：
            事务是否成功
        """
        conn = None
        try:
            conn = self.pool.get_connection()
            cursor = conn.cursor()
            
            for sql, params in operations:
                if params:
                    cursor.execute(sql, params)
                else:
                    cursor.execute(sql)
            
            conn.commit()
            cursor.close()
            
            # 清除缓存
            self._invalidate_cache()
            
            self.logger.info(f'Transaction executed with {len(operations)} operations')
            return True
        
        except Exception as e:
            if conn:
                conn.rollback()
            self.logger.error(f'Transaction failed: {e}')
            return False
        
        finally:
            if conn:
                self.pool.return_connection(conn)
    
    def get_by_id(self, table: str, id_value: Any) -> Optional[Dict]:
        """
        根据 ID 获取单条记录
        
        参数：
            table: 表名
            id_value: ID 值
        
        返回：
            记录字典或 None
        """
        sql = f"SELECT * FROM {table} WHERE id = %s"
        results = self.execute_query(sql, (id_value,))
        return results[0] if results else None
    
    def get_all(self, table: str, limit: Optional[int] = None, offset: int = 0) -> List[Dict]:
        """
        获取所有记录
        
        参数：
            table: 表名
            limit: 限制数量
            offset: 偏移量
        
        返回：
            记录列表
        """
        sql = f"SELECT * FROM {table}"
        params = []
        
        if limit:
            sql += " LIMIT %s OFFSET %s"
            params = [limit, offset]
        
        return self.execute_query(sql, tuple(params) if params else None)
    
    def insert(self, table: str, data: Dict) -> int:
        """
        插入记录
        
        参数：
            table: 表名
            data: 数据字典 {column: value}
        
        返回：
            插入的记录 ID
        """
        columns = ', '.join(data.keys())
        placeholders = ', '.join(['%s'] * len(data))
        values = tuple(data.values())
        
        sql = f"INSERT INTO {table} ({columns}) VALUES ({placeholders})"
        
        conn = None
        try:
            conn = self.pool.get_connection()
            cursor = conn.cursor()
            cursor.execute(sql, values)
            conn.commit()
            
            insert_id = cursor.lastrowid
            cursor.close()
            
            self._invalidate_cache()
            self.logger.debug(f'Insert into {table}: id={insert_id}')
            return insert_id
        
        finally:
            if conn:
                self.pool.return_connection(conn)
    
    def update(self, table: str, id_value: Any, data: Dict) -> int:
        """
        更新记录
        
        参数：
            table: 表名
            id_value: ID 值
            data: 更新数据字典
        
        返回：
            受影响的行数
        """
        set_clause = ', '.join([f"{k} = %s" for k in data.keys()])
        values = tuple(list(data.values()) + [id_value])
        
        sql = f"UPDATE {table} SET {set_clause} WHERE id = %s"
        
        return self.execute_update(sql, values)
    
    def delete(self, table: str, id_value: Any) -> int:
        """
        删除记录
        
        参数：
            table: 表名
            id_value: ID 值
        
        返回：
            受影响的行数
        """
        sql = f"DELETE FROM {table} WHERE id = %s"
        return self.execute_update(sql, (id_value,))
    
    def batch_insert(self, table: str, data_list: List[Dict]) -> List[int]:
        """
        批量插入
        
        参数：
            table: 表名
            data_list: 数据列表
        
        返回：
            插入的 ID 列表
        """
        insert_ids = []
        
        for data in data_list:
            insert_id = self.insert(table, data)
            insert_ids.append(insert_id)
        
        return insert_ids
    
    def count(self, table: str, where: Optional[str] = None, params: Optional[Tuple] = None) -> int:
        """
        获取记录数
        
        参数：
            table: 表名
            where: WHERE 条件
            params: 参数元组
        
        返回：
            记录数
        """
        sql = f"SELECT COUNT(*) as count FROM {table}"
        
        if where:
            sql += f" WHERE {where}"
        
        results = self.execute_query(sql, params)
        return results[0]['count'] if results else 0
    
    def _invalidate_cache(self, key: Optional[str] = None):
        """
        清除缓存
        
        参数：
            key: 缓存键（如果为 None 则清除所有缓存）
        """
        if key:
            self.cache.pop(key, None)
        else:
            self.cache.clear()
    
    def close(self):
        """
        关闭所有连接
        """
        self.pool.close_all()

# ==================== ORM 基础类 ====================

class BaseModel:
    """
    基础模型类
    
    所有数据模型的父类，提供基本的 CRUD 操作
    """
    
    _table = None  # 子类需要指定表名
    _db_manager = None  # 类级别的数据库管理器
    _id_field = 'id'  # ID 字段名
    
    @classmethod
    def set_db_manager(cls, db_manager: DatabaseManager):
        """
        设置数据库管理器
        
        参数：
            db_manager: 数据库管理器实例
        """
        cls._db_manager = db_manager
    
    def __init__(self, **kwargs):
        """
        从字典初始化模型
        
        参数：
            **kwargs: 属性字典
        """
        for key, value in kwargs.items():
            setattr(self, key, value)
    
    @classmethod
    def find_by_id(cls, id_value: Any):
        """
        根据 ID 查找
        
        参数：
            id_value: ID 值
        
        返回：
            模型实例或 None
        """
        if not cls._db_manager or not cls._table:
            raise RuntimeError('Database manager or table not configured')
        
        data = cls._db_manager.get_by_id(cls._table, id_value)
        return cls(**data) if data else None
    
    @classmethod
    def find_all(cls, limit: Optional[int] = None, offset: int = 0):
        """
        获取所有记录
        
        参数：
            limit: 限制数量
            offset: 偏移量
        
        返回：
            模型实例列表
        """
        if not cls._db_manager or not cls._table:
            raise RuntimeError('Database manager or table not configured')
        
        results = cls._db_manager.get_all(cls._table, limit, offset)
        return [cls(**row) for row in results]
    
    def save(self) -> int:
        """
        保存模型（新建或更新）
        
        返回：
            保存的记录 ID
        """
        if not self._db_manager or not self._table:
            raise RuntimeError('Database manager or table not configured')
        
        if hasattr(self, self._id_field) and getattr(self, self._id_field):
            # 更新
            data = self.to_dict()
            id_val = data.pop(self._id_field)
            return self._db_manager.update(self._table, id_val, data)
        else:
            # 新建
            model_id = self._db_manager.insert(self._table, self.to_dict())
            setattr(self, self._id_field, model_id)
            return model_id
    
    def delete(self) -> int:
        """
        删除模型
        
        返回：
            受影响的行数
        """
        if not self._db_manager or not self._table:
            raise RuntimeError('Database manager or table not configured')
        
        if hasattr(self, self._id_field):
            return self._db_manager.delete(self._table, getattr(self, self._id_field))
        return 0
    
    def to_dict(self) -> Dict:
        """
        转换为字典
        
        返回：
            属性字典
        """
        return {k: v for k, v in self.__dict__.items() 
                if not k.startswith('_')}
    
    def __repr__(self) -> str:
        """
        字符串表示
        """
        return f"{self.__class__.__name__}({self.to_dict()})"

# ==================== 全局实例 ====================

# 创建全局数据库管理器实例
db_manager = DatabaseManager(DATABASE_CONFIG)

# 设置基础模型的数据库管理器
BaseModel.set_db_manager(db_manager)
