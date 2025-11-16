# -*- coding: utf-8 -*-
"""
AI-NET-Guard 配置管理模块
负责加载和管理所有应用配置
"""
import os  # 操作系统接口
from pathlib import Path  # 路径操作
from dotenv import load_dotenv  # 环境变量加载

# 加载.env文件中的环境变量
load_dotenv()

# 项目根目录路径
BASE_DIR = Path(__file__).parent.parent

class Config:
    """应用配置类 - 集中管理所有配置项"""

    # ==================== Flask基础配置 ====================
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')  # Flask密钥
    FLASK_ENV = os.getenv('FLASK_ENV', 'development')  # 运行环境
    DEBUG = FLASK_ENV == 'development'  # 调试模式开关

    # ==================== 服务器配置 ====================
    HOST = os.getenv('HOST', '0.0.0.0')  # 监听地址
    PORT = int(os.getenv('PORT', 5000))  # 监听端口

    # ==================== 数据库配置 ====================
    DATABASE_PATH = BASE_DIR / os.getenv('DATABASE_PATH', 'data/ai_net_guard.db')  # 数据库文件路径
    SQLALCHEMY_DATABASE_URI = f'sqlite:///{DATABASE_PATH}'  # SQLAlchemy连接URI
    SQLALCHEMY_TRACK_MODIFICATIONS = False  # 禁用修改跟踪以提升性能
    SQLALCHEMY_ECHO = DEBUG  # 开发模式显示SQL语句

    # ==================== 加密配置 ====================
    ENCRYPTION_KEY_FILE = BASE_DIR / os.getenv('ENCRYPTION_KEY_FILE', 'config/encryption.key')  # 加密密钥文件路径

    # ==================== AI配置 ====================
    # 硅基流动配置（默认）
    SILICONFLOW_API_KEY = os.getenv('SILICONFLOW_API_KEY', '')  # API密钥
    SILICONFLOW_BASE_URL = os.getenv('SILICONFLOW_BASE_URL', 'https://api.siliconflow.cn/v1')  # API基础URL
    SILICONFLOW_MODEL = os.getenv('SILICONFLOW_MODEL', 'Qwen/Qwen2.5-7B-Instruct')  # 模型名称
    SILICONFLOW_TEMPERATURE = float(os.getenv('SILICONFLOW_TEMPERATURE', 0.7))  # 温度参数

    # OpenAI配置
    OPENAI_API_KEY = os.getenv('OPENAI_API_KEY', '')  # API密钥
    OPENAI_BASE_URL = os.getenv('OPENAI_BASE_URL', 'https://api.openai.com/v1')  # API基础URL
    OPENAI_MODEL = os.getenv('OPENAI_MODEL', 'gpt-4-turbo-preview')  # 模型名称
    OPENAI_TEMPERATURE = float(os.getenv('OPENAI_TEMPERATURE', 0.7))  # 温度参数

    # DeepSeek配置
    DEEPSEEK_API_KEY = os.getenv('DEEPSEEK_API_KEY', '')  # API密钥
    DEEPSEEK_BASE_URL = os.getenv('DEEPSEEK_BASE_URL', 'https://api.deepseek.com/v1')  # API基础URL
    DEEPSEEK_MODEL = os.getenv('DEEPSEEK_MODEL', 'deepseek-chat')  # 模型名称
    DEEPSEEK_TEMPERATURE = float(os.getenv('DEEPSEEK_TEMPERATURE', 0.7))  # 温度参数

    # ==================== 监控配置 ====================
    MONITOR_INTERVAL = int(os.getenv('MONITOR_INTERVAL', 30))  # 监控间隔（秒）
    STATUS_REFRESH_INTERVAL = int(os.getenv('STATUS_REFRESH_INTERVAL', 1800))  # 状态刷新间隔（秒）
    PERFORMANCE_DATA_RETENTION_DAYS = int(os.getenv('PERFORMANCE_DATA_RETENTION_DAYS', 30))  # 数据保留天数

    # ==================== 告警配置 ====================
    ALERT_CPU_WARNING = int(os.getenv('ALERT_CPU_WARNING', 70))  # CPU警告阈值
    ALERT_CPU_CRITICAL = int(os.getenv('ALERT_CPU_CRITICAL', 90))  # CPU严重阈值
    ALERT_MEMORY_WARNING = int(os.getenv('ALERT_MEMORY_WARNING', 80))  # 内存警告阈值
    ALERT_MEMORY_CRITICAL = int(os.getenv('ALERT_MEMORY_CRITICAL', 95))  # 内存严重阈值
    ALERT_TEMP_WARNING = int(os.getenv('ALERT_TEMP_WARNING', 60))  # 温度警告阈值
    ALERT_TEMP_CRITICAL = int(os.getenv('ALERT_TEMP_CRITICAL', 75))  # 温度严重阈值
    ALERT_DEDUPE_INTERVAL = int(os.getenv('ALERT_DEDUPE_INTERVAL', 300))  # 告警去重间隔（秒）

    # ==================== 邮件通知配置 ====================
    SMTP_ENABLED = os.getenv('SMTP_ENABLED', 'false').lower() == 'true'  # 是否启用邮件
    SMTP_SERVER = os.getenv('SMTP_SERVER', 'smtp.example.com')  # SMTP服务器
    SMTP_PORT = int(os.getenv('SMTP_PORT', 587))  # SMTP端口
    SMTP_USERNAME = os.getenv('SMTP_USERNAME', '')  # SMTP用户名
    SMTP_PASSWORD = os.getenv('SMTP_PASSWORD', '')  # SMTP密码
    SMTP_FROM = os.getenv('SMTP_FROM', 'AI-NET-Guard <noreply@example.com>')  # 发件人
    SMTP_TO = os.getenv('SMTP_TO', 'admin@example.com')  # 收件人

    # ==================== 钉钉通知配置 ====================
    DINGTALK_ENABLED = os.getenv('DINGTALK_ENABLED', 'false').lower() == 'true'  # 是否启用钉钉
    DINGTALK_WEBHOOK = os.getenv('DINGTALK_WEBHOOK', '')  # 钉钉Webhook地址

    # ==================== 企业微信通知配置 ====================
    WECHAT_WORK_ENABLED = os.getenv('WECHAT_WORK_ENABLED', 'false').lower() == 'true'  # 是否启用企业微信
    WECHAT_WORK_WEBHOOK = os.getenv('WECHAT_WORK_WEBHOOK', '')  # 企业微信Webhook地址

    # ==================== 日志配置 ====================
    LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')  # 日志级别
    LOG_FILE = BASE_DIR / os.getenv('LOG_FILE', 'logs/ai_net_guard.log')  # 日志文件路径
    LOG_MAX_SIZE = int(os.getenv('LOG_MAX_SIZE', 10)) * 1024 * 1024  # 日志文件最大大小（字节）
    LOG_BACKUP_COUNT = int(os.getenv('LOG_BACKUP_COUNT', 5))  # 日志文件备份数量

    # ==================== 性能优化配置 ====================
    MAX_CONCURRENT_CONNECTIONS = int(os.getenv('MAX_CONCURRENT_CONNECTIONS', 50))  # 最大并发连接数
    SSH_TIMEOUT = int(os.getenv('SSH_TIMEOUT', 10))  # SSH连接超时（秒）
    COMMAND_TIMEOUT = int(os.getenv('COMMAND_TIMEOUT', 30))  # 命令执行超时（秒）
    CACHE_TIMEOUT = int(os.getenv('CACHE_TIMEOUT', 300))  # 缓存超时（秒）

    # ==================== SocketIO配置 ====================
    SOCKETIO_ASYNC_MODE = 'threading'  # 异步模式（threading模式兼容所有平台）
    SOCKETIO_CORS_ALLOWED_ORIGINS = '*'  # 允许跨域（生产环境应限制）
    SOCKETIO_PING_TIMEOUT = 60  # Ping超时（秒）
    SOCKETIO_PING_INTERVAL = 25  # Ping间隔（秒）

    @staticmethod
    def init_app(app):
        """
        初始化应用配置
        创建必要的目录结构
        """
        # 确保数据目录存在
        Config.DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)  # 创建数据库目录

        # 确保配置目录存在
        Config.ENCRYPTION_KEY_FILE.parent.mkdir(parents=True, exist_ok=True)  # 创建配置目录

        # 确保日志目录存在
        Config.LOG_FILE.parent.mkdir(parents=True, exist_ok=True)  # 创建日志目录

        # 确保报告目录存在
        (BASE_DIR / 'reports').mkdir(parents=True, exist_ok=True)  # 创建报告目录