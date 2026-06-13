# -*- coding: utf-8 -*-
"""
连锁洗衣店管理系统 - 工具函数模块

功能：
- 加密、解密、哈希操作
- 日志管理
- 数据验证与格式化
- 文件处理
- 分页工具
"""

import re
import os
import hashlib
import random
import string
import logging
import logging.handlers
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional, Tuple
from cryptography.fernet import Fernet

# ==================== 加密工具 ====================

class EncryptionUtils:
    """
    AES 加密工具类
    
    功能：
    - AES-256 加密/解密
    - 密码哈希
    - 密钥生成和管理
    """
    
    def __init__(self, key: Optional[str] = None):
        """
        初始化加密工具
        
        参数：
            key: 加密密钥（如果为空则生成新密钥）
        """
        if key:
            self.key = key.encode() if isinstance(key, str) else key
        else:
            self.key = Fernet.generate_key()
        
        self.cipher_suite = Fernet(self.key)
    
    def encrypt(self, plaintext: str) -> str:
        """
        加密字符串
        
        参数：
            plaintext: 明文
        
        返回：
            密文（Base64 编码）
        """
        return self.cipher_suite.encrypt(plaintext.encode()).decode()
    
    def decrypt(self, ciphertext: str) -> str:
        """
        解密字符串
        
        参数：
            ciphertext: 密文
        
        返回：
            明文
        """
        try:
            return self.cipher_suite.decrypt(ciphertext.encode()).decode()
        except Exception as e:
            raise ValueError(f'Decryption failed: {e}')
    
    @staticmethod
    def hash_password(password: str, salt: Optional[str] = None) -> Tuple[str, str]:
        """
        密码哈希（PBKDF2）
        
        参数：
            password: 密码
            salt: 盐值（如果为空则生成新盐值）
        
        返回：
            (哈希值, 盐值) 元组
        """
        if not salt:
            salt = os.urandom(16).hex()
        
        hashed = hashlib.pbkdf2_hmac(
            'sha256',
            password.encode(),
            salt.encode(),
            100000  # 迭代次数
        ).hex()
        
        return hashed, salt
    
    @staticmethod
    def verify_password(password: str, hashed: str, salt: str) -> bool:
        """
        验证密码
        
        参数：
            password: 密码
            hashed: 哈希值
            salt: 盐值
        
        返回：
            密码是否正确
        """
        new_hash, _ = EncryptionUtils.hash_password(password, salt)
        return new_hash == hashed
    
    @staticmethod
    def generate_random_key(length: int = 32) -> str:
        """
        生成随机密钥
        
        参数：
            length: 密钥长度
        
        返回：
            随机密钥
        """
        return ''.join(random.choices(string.ascii_letters + string.digits, k=length))

# ==================== 验证工具 ====================

class ValidationUtils:
    """
    数据验证工具类
    
    功能：
    - 邮箱、电话、身份证验证
    - 日期、时间、金额验证
    - 业务规则验证
    """
    
    @staticmethod
    def validate_email(email: str) -> bool:
        """
        验证邮箱格式
        
        参数：
            email: 邮箱地址
        
        返回：
            邮箱是否有效
        """
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return re.match(pattern, email) is not None
    
    @staticmethod
    def validate_phone(phone: str) -> bool:
        """
        验证手机号
        
        参数：
            phone: 手机号
        
        返回：
            手机号是否有效
        """
        # 中国手机号格式
        pattern = r'^1[3-9]\d{9}$'
        return re.match(pattern, phone) is not None
    
    @staticmethod
    def validate_id_card(id_card: str) -> bool:
        """
        验证身份证号
        
        参数：
            id_card: 身份证号
        
        返回：
            身份证号是否有效
        """
        if len(id_card) != 18:
            return False
        
        if not id_card[:-1].isdigit() and not (id_card[:-1].isdigit() or id_card[-1] == 'X'):
            return False
        
        # 校验位计算
        weights = [7, 9, 10, 5, 8, 4, 2, 1, 6, 3, 7, 9, 10, 5, 8, 4, 2]
        checksum = sum(int(id_card[i]) * weights[i] for i in range(17)) % 11
        
        check_codes = '10X98765432'
        return check_codes[checksum] == id_card[-1]
    
    @staticmethod
    def validate_salary(salary: float) -> bool:
        """
        验证工资金额
        
        参数：
            salary: 工资金额
        
        返回：
            工资金额是否有效
        """
        return isinstance(salary, (int, float)) and 0 < salary <= 999999.99
    
    @staticmethod
    def validate_date_range(start_date: datetime, end_date: datetime) -> bool:
        """
        验证日期范围
        
        参数：
            start_date: 开始日期
            end_date: 结束日期
        
        返回：
            日期范围是否有效
        """
        return start_date <= end_date
    
    @staticmethod
    def validate_percentage(value: float) -> bool:
        """
        验证百分比
        
        参数：
            value: 百分比值（0-1）
        
        返回：
            百分比是否有效
        """
        return 0 <= value <= 1

# ==================== 日志工具 ====================

class LoggerUtils:
    """
    日志管理工具类
    
    功能：
    - 配置日志输出
    - 支持文件和控制台日志
    - 自动日志轮转
    """
    
    _loggers = {}  # 日志记录器缓存
    
    @staticmethod
    def setup_logger(name: str, log_level=logging.INFO, log_file: Optional[str] = None):
        """
        设置日志记录器
        
        参数：
            name: 日志记录器名称
            log_level: 日志级别
            log_file: 日志文件路径
        
        返回：
            日志记录器对象
        """
        
        # 如果已存在则直接返回
        if name in LoggerUtils._loggers:
            return LoggerUtils._loggers[name]
        
        logger = logging.getLogger(name)
        logger.setLevel(log_level)
        
        # 避免重复添加处理器
        if logger.handlers:
            return logger
        
        # 文件处理器（自动轮转）
        if log_file:
            os.makedirs(os.path.dirname(log_file) or '.', exist_ok=True)
            file_handler = logging.handlers.RotatingFileHandler(
                log_file,
                maxBytes=10485760,  # 10MB
                backupCount=5
            )
            file_handler.setLevel(log_level)
        else:
            file_handler = None
        
        # 控制台处理器
        console_handler = logging.StreamHandler()
        console_handler.setLevel(log_level if log_level != logging.DEBUG else logging.INFO)
        
        # 格式化器
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        
        if file_handler:
            file_handler.setFormatter(formatter)
            logger.addHandler(file_handler)
        
        console_handler.setFormatter(formatter)
        logger.addHandler(console_handler)
        
        LoggerUtils._loggers[name] = logger
        return logger

# ==================== 格式化工具 ====================

class FormatterUtils:
    """
    数据格式化工具类
    
    功能：
    - 格式化日期、时间
    - 格式化金额、数字
    - 格式化电话、身份证
    - 时间差格式化
    """
    
    @staticmethod
    def format_currency(amount: float, currency: str = 'CNY') -> str:
        """
        格式化货币
        
        参数：
            amount: 金额
            currency: 货币单位
        
        返回：
            格式化后的货币字符串
        """
        symbols = {
            'CNY': '¥',
            'USD': '$',
            'EUR': '€',
        }
        symbol = symbols.get(currency, currency)
        return f"{symbol}{amount:.2f}"
    
    @staticmethod
    def format_date(date_obj: datetime, format_str: str = '%Y-%m-%d') -> str:
        """
        格式化日期
        
        参数：
            date_obj: 日期对象
            format_str: 格式字符串
        
        返回：
            格式化后的日期字符串
        """
        return date_obj.strftime(format_str)
    
    @staticmethod
    def format_datetime(dt: datetime, format_str: str = '%Y-%m-%d %H:%M:%S') -> str:
        """
        格式化日期时间
        
        参数：
            dt: 日期时间对象
            format_str: 格式字符串
        
        返回：
            格式化后的日期时间字符串
        """
        return dt.strftime(format_str)
    
    @staticmethod
    def format_phone(phone: str) -> str:
        """
        格式化电话号码
        
        参数：
            phone: 电话号码
        
        返回：
            格式化后的电话号码
        """
        if len(phone) == 11:
            return f"{phone[:3]}-{phone[3:7]}-{phone[7:]}"
        return phone
    
    @staticmethod
    def format_id_card(id_card: str) -> str:
        """
        格式化身份证号
        
        参数：
            id_card: 身份证号
        
        返回：
            格式化后的身份证号（隐藏中间部分）
        """
        if len(id_card) >= 18:
            return f"{id_card[:6]}{'*'*8}{id_card[14:]}"
        return id_card
    
    @staticmethod
    def humanize_duration(seconds: int) -> str:
        """
        将秒数转换为可读格式
        
        参数：
            seconds: 秒数
        
        返回：
            可读的时间字符串
        """
        if seconds < 60:
            return f"{seconds}秒"
        elif seconds < 3600:
            minutes = seconds // 60
            secs = seconds % 60
            return f"{minutes}分{secs}秒"
        else:
            hours = seconds // 3600
            minutes = (seconds % 3600) // 60
            return f"{hours}小时{minutes}分钟"
    
    @staticmethod
    def format_percentage(value: float, decimal_places: int = 2) -> str:
        """
        格式化百分比
        
        参数：
            value: 百分比值（0-1）
            decimal_places: 小数位数
        
        返回：
            格式化后的百分比字符串
        """
        return f"{value*100:.{decimal_places}f}%"

# ==================== 文件处理工具 ====================

class FileUtils:
    """
    文件处理工具类
    
    功能：
    - 生成唯一文件名
    - 保存/读取文件
    - 文件验证
    - 文件删除
    """
    
    @staticmethod
    def generate_unique_filename(original_filename: str) -> str:
        """
        生成唯一文件名
        
        参数：
            original_filename: 原始文件名
        
        返回：
            唯一文件名
        """
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        random_suffix = ''.join(random.choices(string.ascii_letters + string.digits, k=8))
        ext = os.path.splitext(original_filename)[1]
        return f"{timestamp}_{random_suffix}{ext}"
    
    @staticmethod
    def save_file(file_content: bytes, filename: str, directory: str = 'uploads') -> str:
        """
        保存文件
        
        参数：
            file_content: 文件内容
            filename: 文件名
            directory: 目录
        
        返回：
            文件路径
        """
        os.makedirs(directory, exist_ok=True)
        filepath = os.path.join(directory, filename)
        
        with open(filepath, 'wb') as f:
            f.write(file_content)
        
        return filepath
    
    @staticmethod
    def read_file(filepath: str) -> bytes:
        """
        读取文件
        
        参数：
            filepath: 文件路径
        
        返回：
            文件内容
        """
        with open(filepath, 'rb') as f:
            return f.read()
    
    @staticmethod
    def validate_file_size(filesize: int, max_size_mb: int = 100) -> bool:
        """
        验证文件大小
        
        参数：
            filesize: 文件大小（字节）
            max_size_mb: 最大大小（MB）
        
        返回：
            文件大小是否有效
        """
        max_bytes = max_size_mb * 1024 * 1024
        return filesize <= max_bytes
    
    @staticmethod
    def validate_file_type(filename: str, allowed_types: List[str]) -> bool:
        """
        验证文件类型
        
        参数：
            filename: 文件名
            allowed_types: 允许的文件类型列表
        
        返回：
            文件类型是否有效
        """
        ext = os.path.splitext(filename)[1].lower()
        return ext in allowed_types
    
    @staticmethod
    def delete_file(filepath: str) -> bool:
        """
        删除文件
        
        参数：
            filepath: 文件路径
        
        返回：
            删除是否成功
        """
        try:
            if os.path.exists(filepath):
                os.remove(filepath)
            return True
        except Exception:
            return False

# ==================== 分页工具 ====================

class PaginationUtils:
    """
    分页工具类
    
    功能：
    - 计算分页参数
    - 生成分页信息
    """
    
    @staticmethod
    def paginate(items: List[Any], page: int = 1, page_size: int = 10) -> Dict:
        """
        对列表进行分页
        
        参数：
            items: 项目列表
            page: 页码（从 1 开始）
            page_size: 每页项目数
        
        返回：
            分页信息字典
        """
        total_count = len(items)
        total_pages = (total_count + page_size - 1) // page_size
        
        # 检查页码有效性
        if page < 1:
            page = 1
        if page > total_pages and total_pages > 0:
            page = total_pages
        
        start_idx = (page - 1) * page_size
        end_idx = start_idx + page_size
        
        return {
            'items': items[start_idx:end_idx],
            'current_page': page,
            'total_pages': total_pages,
            'total_count': total_count,
            'page_size': page_size,
            'has_next': page < total_pages,
            'has_prev': page > 1,
            'start_index': start_idx + 1,
            'end_index': min(end_idx, total_count),
        }
    
    @staticmethod
    def paginate_query(query_results: List[Dict], page: int = 1, page_size: int = 10) -> Dict:
        """
        对数据库查询结果进行分页
        
        参数：
            query_results: 查询结果列表
            page: 页码
            page_size: 每页项目数
        
        返回：
            分页信息字典
        """
        return PaginationUtils.paginate(query_results, page, page_size)

# ==================== 时间工具 ====================

class DateTimeUtils:
    """
    日期时间工具类
    
    功能：
    - 日期计算
    - 工作日判断
    - 时间段检查
    """
    
    @staticmethod
    def add_days(date_obj: datetime, days: int) -> datetime:
        """
        添加天数
        
        参数：
            date_obj: 日期对象
            days: 天数
        
        返回：
            新的日期对象
        """
        return date_obj + timedelta(days=days)
    
    @staticmethod
    def get_date_range(start_date: datetime, end_date: datetime) -> List[datetime]:
        """
        获取日期范围内的所有日期
        
        参数：
            start_date: 开始日期
            end_date: 结束日期
        
        返回：
            日期列表
        """
        dates = []
        current = start_date
        
        while current <= end_date:
            dates.append(current)
            current = DateTimeUtils.add_days(current, 1)
        
        return dates
    
    @staticmethod
    def is_working_day(date_obj: datetime) -> bool:
        """
        判断是否工作日
        
        参数：
            date_obj: 日期对象
        
        返回：
            是否工作日（周一到周五）
        """
        return date_obj.weekday() < 5
    
    @staticmethod
    def get_working_days(start_date: datetime, end_date: datetime) -> int:
        """
        获取工作日数量
        
        参数：
            start_date: 开始日期
            end_date: 结束日期
        
        返回：
            工作日数量
        """
        dates = DateTimeUtils.get_date_range(start_date, end_date)
        return sum(1 for date in dates if DateTimeUtils.is_working_day(date))

# ==================== 哈希工具 ====================

class HashUtils:
    """
    哈希工具类
    
    功能：
    - MD5、SHA256 哈希
    - 验证哈希
    """
    
    @staticmethod
    def sha256(data: str) -> str:
        """
        SHA256 哈希
        
        参数：
            data: 数据
        
        返回：
            哈希值
        """
        return hashlib.sha256(data.encode()).hexdigest()
    
    @staticmethod
    def md5(data: str) -> str:
        """
        MD5 哈希
        
        参数：
            data: 数据
        
        返回：
            哈希值
        """
        return hashlib.md5(data.encode()).hexdigest()
