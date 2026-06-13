# -*- coding: utf-8 -*-
"""
连锁洗衣店管理系统 - 配置管理模块

功能：
- 集中管理所有系统配置
- 支持不同环境（开发、测试、生产）
- 敏感信息加密存储
- 动态配置重载
"""

import os
from datetime import datetime
from enum import Enum

# ==================== 环境配置 ====================

APP_ENV = os.getenv('APP_ENV', 'development')  # development, testing, production
DEBUG = APP_ENV == 'development'

# ==================== 数据库配置 ====================

DATABASE_CONFIG = {
    'host': os.getenv('DB_HOST', 'localhost'),
    'port': int(os.getenv('DB_PORT', 3306)),
    'user': os.getenv('DB_USER', 'laundry_user'),
    'password': os.getenv('DB_PASSWORD', 'laundry_password'),
    'database': os.getenv('DB_NAME', 'laundry_management'),
    'pool_size': int(os.getenv('DB_POOL_SIZE', 10)),
    'pool_recycle': 3600,  # 连接回收时间（秒）
    'charset': 'utf8mb4',
    'autocommit': False,
}

# ==================== 应用配置 ====================

APP_CONFIG = {
    'app_name': 'Laundry Chain Management System',
    'version': '1.0.0',
    'debug': DEBUG,
    'log_level': 'DEBUG' if DEBUG else 'INFO',
    'max_workers': 4,  # 线程池大小
    'cache_ttl': 3600,  # 缓存过期时间（秒）
    'upload_dir': './uploads',  # 文件上传目录
    'log_dir': './logs',  # 日志目录
    'backup_dir': './backups',  # 备份目录
    'max_upload_size': 100 * 1024 * 1024,  # 100MB
}

# ==================== 业务规则配置 ====================

BUSINESS_CONFIG = {
    # 工作时间
    'work_start_time': '08:00',  # 工作开始时间
    'work_end_time': '18:00',  # 工作结束时间
    'lunch_start': '12:00',  # 午休开始
    'lunch_end': '13:00',  # 午休结束
    'lunch_duration': 1,  # 午休时长（小时）
    
    # 工作制度
    'max_daily_hours': 8,  # 每日最大工作时数
    'max_weekly_hours': 40,  # 每周最大工作时数
    'tolerance_minutes': 5,  # 迟到容忍度（分钟）
    'early_leave_penalty': 0.5,  # 早退扣款比例（小时）
    
    # 工资
    'overtime_rate': 1.5,  # 加班倍数
    'weekend_rate': 2.0,  # 周末倍数
    'holiday_rate': 3.0,  # 假日倍数
    'insurance_rate': 0.11,  # 社保费率
    'tax_threshold': 3500,  # 个税起征点
    
    # 年假
    'annual_leave_default': 10,  # 默认年假天数
    'annual_leave_max': 30,  # 最多可积累年假
    
    # 衣物定价
    'base_prices': {
        'shirt': 15,
        'pants': 20,
        'dress': 25,
        'coat': 30,
        'suit': 50,
        'tie': 5,
        'underwear': 8,
        'sock': 3,
        'bedding': 35,
    },
    
    # 材质系数
    'material_multipliers': {
        'cotton': 1.0,
        'silk': 1.5,
        'wool': 1.3,
        'polyester': 0.9,
        'blend': 1.1,
        'linen': 1.2,
    },
    
    # 考勤
    'allowed_late_times': 3,  # 一月允许迟到次数
    'allowed_early_leaves': 2,  # 一月允许早退次数
    
    # 订单
    'default_process_time_hours': 48,  # 默认处理时间
    'express_service_available': True,  # 快速服务可用
    'express_hours': 24,  # 快速服务时间（小时）
    'express_fee_rate': 1.5,  # 快速服务费率
}

# ==================== 编码系统配置 ====================

ENCODING_CONFIG = {
    'algorithm': 'AES-256-CBC',
    'hash_algorithm': 'SHA256',
    'salt_length': 16,
    'key_rotation_days': 90,
    'code_valid_days': 365,  # 编码有效期
    'code_format': '{date}-{store:04d}-{seq:06d}-{hash}',
}

# ==================== Pygame 配置 ====================

PYGAME_CONFIG = {
    'screen_width': 1920,
    'screen_height': 1080,
    'fps': 60,
    'theme': 'dark',  # dark / light
    'font_name': None,  # 系统默认字体
    'font_size': 14,
    'font_large': 20,
    'font_small': 12,
    
    # 颜色方案
    'colors': {
        'dark': {
            'background': (30, 30, 40),
            'panel': (50, 50, 65),
            'text': (255, 255, 255),
            'text_dim': (200, 200, 200),
            'border': (100, 100, 120),
            'primary': (100, 150, 255),
            'success': (100, 200, 100),
            'warning': (255, 180, 100),
            'error': (255, 100, 100),
        },
        'light': {
            'background': (245, 245, 250),
            'panel': (255, 255, 255),
            'text': (0, 0, 0),
            'text_dim': (100, 100, 100),
            'border': (200, 200, 200),
            'primary': (100, 150, 255),
            'success': (100, 180, 100),
            'warning': (255, 150, 50),
            'error': (255, 80, 80),
        }
    },
    
    # 动画配置
    'animation_enabled': True,
    'animation_duration': 300,  # 毫秒
    'transition_duration': 500,  # 毫秒
}

# ==================== 日志配置 ====================

LOGGING_CONFIG = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'standard': {
            'format': '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        },
        'detailed': {
            'format': '%(asctime)s - %(name)s - %(levelname)s - %(filename)s:%(lineno)d - %(message)s'
        },
    },
    'handlers': {
        'console': {
            'class': 'logging.StreamHandler',
            'level': 'INFO',
            'formatter': 'standard',
            'stream': 'ext://sys.stdout'
        },
        'file': {
            'class': 'logging.handlers.RotatingFileHandler',
            'level': 'DEBUG',
            'formatter': 'detailed',
            'filename': 'logs/app.log',
            'maxBytes': 10485760,  # 10MB
            'backupCount': 5
        },
    },
    'root': {
        'level': 'DEBUG' if DEBUG else 'INFO',
        'handlers': ['console', 'file']
    }
}

# ==================== 权限配置 ====================

class UserRole(Enum):
    """用户角色枚举"""
    ADMIN = 'admin'  # 管理员
    MANAGER = 'manager'  # 店长
    SUPERVISOR = 'supervisor'  # 主管
    STAFF = 'staff'  # 员工
    CUSTOMER = 'customer'  # 顾客

PERMISSION_CONFIG = {
    UserRole.ADMIN.value: {
        'employees': ['create', 'read', 'update', 'delete', 'export'],
        'payroll': ['create', 'read', 'update', 'delete', 'export'],
        'orders': ['create', 'read', 'update', 'delete', 'export'],
        'inventory': ['create', 'read', 'update', 'delete', 'export'],
        'finance': ['create', 'read', 'update', 'delete', 'export'],
        'reports': ['create', 'read', 'export'],
        'system': ['configure', 'backup', 'restore'],
    },
    UserRole.MANAGER.value: {
        'employees': ['read', 'update', 'export'],
        'payroll': ['read', 'export'],
        'orders': ['read', 'update', 'export'],
        'inventory': ['read', 'update'],
        'finance': ['read', 'export'],
        'reports': ['read', 'export'],
    },
    UserRole.SUPERVISOR.value: {
        'employees': ['read'],
        'orders': ['read', 'update'],
        'inventory': ['read', 'update'],
    },
    UserRole.STAFF.value: {
        'orders': ['read', 'update'],
        'inventory': ['read'],
    },
}

# ==================== 邮件配置 ====================

EMAIL_CONFIG = {
    'enabled': True,
    'smtp_server': os.getenv('SMTP_SERVER', 'smtp.gmail.com'),
    'smtp_port': int(os.getenv('SMTP_PORT', 587)),
    'sender_email': os.getenv('SENDER_EMAIL', 'noreply@laundry.com'),
    'sender_password': os.getenv('SENDER_PASSWORD', ''),
    'use_tls': True,
}

# ==================== 第三方集成 ====================

THIRD_PARTY_CONFIG = {
    # RFID 读取器配置
    'rfid': {
        'enabled': True,
        'port': '/dev/ttyUSB0',  # Linux
        'baudrate': 9600,
        'timeout': 1,
    },
    
    # 支付网关
    'payment': {
        'enabled': True,
        'provider': 'alipay',  # alipay / wechat / stripe
        'api_key': os.getenv('PAYMENT_API_KEY', ''),
        'api_secret': os.getenv('PAYMENT_API_SECRET', ''),
    },
    
    # 短信服务
    'sms': {
        'enabled': True,
        'provider': 'aliyun',  # aliyun / tencent / twilio
        'access_key': os.getenv('SMS_ACCESS_KEY', ''),
        'access_secret': os.getenv('SMS_ACCESS_SECRET', ''),
    },
}

# ==================== 功能开关 ====================

FEATURE_FLAGS = {
    'enable_email_notifications': True,
    'enable_sms_notifications': True,
    'enable_rfid_tracking': True,
    'enable_analytics': True,
    'enable_backup': True,
    'enable_api': True,
    'enable_mobile_app': True,
    'enable_multi_language': False,
}

# ==================== 系统常量 ====================

SYSTEM_CONSTANTS = {
    'MAX_LOGIN_ATTEMPTS': 5,  # 最大登录尝试次数
    'LOGIN_LOCK_DURATION': 900,  # 登录锁定时长（秒）
    'SESSION_TIMEOUT': 1800,  # 会话超时（秒）
    'PASSWORD_MIN_LENGTH': 8,  # 密码最少长度
    'PASSWORD_EXPIRY_DAYS': 90,  # 密码过期天数
    'MAX_GARMENTS_PER_ORDER': 100,  # 单个订单最多衣物数
    'MAX_FILE_UPLOAD_SIZE': 100 * 1024 * 1024,  # 100MB
    'DEFAULT_PAGE_SIZE': 20,  # 默认分页大小
}

# ==================== 配置验证 ====================

def validate_config():
    """
    验证所有配置项
    
    返回：
        bool: 配置是否有效
    """
    
    errors = []
    
    # 验证数据库配置
    if not DATABASE_CONFIG['host']:
        errors.append('Database host is not configured')
    if not DATABASE_CONFIG['user']:
        errors.append('Database user is not configured')
    
    # 验证应用配置
    if not os.path.exists(APP_CONFIG['upload_dir']):
        os.makedirs(APP_CONFIG['upload_dir'], exist_ok=True)
    
    if not os.path.exists(APP_CONFIG['log_dir']):
        os.makedirs(APP_CONFIG['log_dir'], exist_ok=True)
    
    if not os.path.exists(APP_CONFIG['backup_dir']):
        os.makedirs(APP_CONFIG['backup_dir'], exist_ok=True)
    
    # 验证业务规则
    if BUSINESS_CONFIG['max_daily_hours'] <= 0:
        errors.append('max_daily_hours must be positive')
    
    # 验证 Pygame 配置
    if PYGAME_CONFIG['screen_width'] < 800 or PYGAME_CONFIG['screen_height'] < 600:
        errors.append('Screen resolution too small')
    
    if errors:
        raise ValueError('Configuration validation failed:\n' + '\n'.join(errors))
    
    return True

# ==================== 配置加载器 ====================

def get_config(key: str, default=None):
    """
    获取配置值
    
    参数：
        key: 配置键（支持点号分隔，如 'DATABASE_CONFIG.host'）
        default: 默认值
    
    返回：
        配置值
    """
    
    try:
        parts = key.split('.')
        
        if len(parts) == 1:
            # 从全局变量获取
            return globals().get(key, default)
        else:
            # 从嵌套字典获取
            config_dict = globals().get(parts[0])
            
            if config_dict is None:
                return default
            
            for part in parts[1:]:
                if isinstance(config_dict, dict):
                    config_dict = config_dict.get(part)
                else:
                    return default
            
            return config_dict if config_dict is not None else default
    
    except Exception:
        return default

# 启动时验证配置
if __name__ != '__main__':
    try:
        validate_config()
    except ValueError as e:
        print(f'Warning: {e}')
