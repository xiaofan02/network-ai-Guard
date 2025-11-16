# -*- coding: utf-8 -*-
"""
数据库模型定义模块
定义所有数据表结构和ORM模型
"""
from datetime import datetime  # 日期时间处理
from flask_sqlalchemy import SQLAlchemy  # SQLAlchemy Flask扩展
from sqlalchemy import Index  # 索引定义

# 创建SQLAlchemy实例
db = SQLAlchemy()  # 数据库ORM实例


class DeviceGroup(db.Model):
    """设备分组表 - 用于设备分类管理"""

    __tablename__ = 'device_groups'  # 数据表名称

    # 主键
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)  # 分组ID（自增主键）

    # 基本信息
    name = db.Column(db.String(100), nullable=False, unique=True)  # 分组名称（唯一）
    group_type = db.Column(db.String(50), nullable=False, default='custom')  # 分组类型：region/type/priority/custom
    description = db.Column(db.String(500))  # 分组描述
    color = db.Column(db.String(20), default='#3498db')  # 分组颜色标识（用于前端显示）

    # 时间戳
    created_at = db.Column(db.DateTime, default=datetime.utcnow)  # 创建时间
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)  # 更新时间

    # 关联关系
    devices = db.relationship('Device', backref='group', lazy='dynamic')  # 反向引用到设备

    def to_dict(self):
        """转换为字典格式"""
        return {
            'id': self.id,  # 分组ID
            'name': self.name,  # 分组名称
            'group_type': self.group_type,  # 分组类型
            'description': self.description,  # 描述
            'color': self.color,  # 颜色
            'device_count': self.devices.count(),  # 设备数量
            'created_at': self.created_at.isoformat() if self.created_at else None,  # 创建时间
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,  # 更新时间
        }


class Device(db.Model):
    """设备表 - 存储网络设备信息"""

    __tablename__ = 'devices'  # 数据表名称

    # 主键
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)  # 设备ID（自增主键）

    # 基本信息
    hostname = db.Column(db.String(255))  # 主机名（自动获取）
    ip_address = db.Column(db.String(50), nullable=False, unique=True)  # IP地址（唯一）
    device_type = db.Column(db.String(50), nullable=False)  # 设备类型：cisco_ios/huawei/h3c/fortinet/ruijie/juniper/linux

    # 连接信息（密码已加密）
    username = db.Column(db.String(100), nullable=False)  # SSH用户名
    password = db.Column(db.Text, nullable=False)  # SSH密码（加密存储）
    ssh_port = db.Column(db.Integer, default=22)  # SSH端口号
    enable_password = db.Column(db.Text)  # Enable密码（加密存储，Cisco等设备需要）

    # 分组信息
    group_id = db.Column(db.Integer, db.ForeignKey('device_groups.id'))  # 所属分组ID

    # 设备元信息
    vendor = db.Column(db.String(100))  # 厂商：Cisco/Huawei/H3C/Fortinet/Ruijie/Juniper
    model = db.Column(db.String(100))  # 型号
    serial_number = db.Column(db.String(100))  # 序列号
    os_version = db.Column(db.String(100))  # 操作系统版本
    location = db.Column(db.String(255))  # 物理位置

    # 状态信息
    status = db.Column(db.String(20), default='unknown')  # 状态：online/offline/unknown
    last_seen = db.Column(db.DateTime)  # 最后在线时间
    priority = db.Column(db.Integer, default=3)  # 优先级：1-高 2-中 3-低

    # 监控配置
    monitor_enabled = db.Column(db.Boolean, default=True)  # 是否启用监控
    alert_enabled = db.Column(db.Boolean, default=True)  # 是否启用告警

    # 时间戳
    created_at = db.Column(db.DateTime, default=datetime.utcnow)  # 创建时间
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)  # 更新时间

    # 关联关系
    monitoring_data = db.relationship('MonitoringData', backref='device', lazy='dynamic', cascade='all, delete-orphan')  # 监控数据
    alert_records = db.relationship('AlertRecord', backref='device', lazy='dynamic', cascade='all, delete-orphan')  # 告警记录
    command_history = db.relationship('CommandHistory', backref='device', lazy='dynamic', cascade='all, delete-orphan')  # 命令历史

    # 索引定义
    __table_args__ = (
        Index('idx_device_ip', 'ip_address'),  # IP地址索引
        Index('idx_device_status', 'status'),  # 状态索引
        Index('idx_device_group', 'group_id'),  # 分组索引
    )

    def to_dict(self, include_password=False):
        """
        转换为字典格式
        Args:
            include_password: 是否包含密码（默认不包含）
        """
        data = {
            'id': self.id,  # 设备ID
            'hostname': self.hostname,  # 主机名
            'ip_address': self.ip_address,  # IP地址
            'device_type': self.device_type,  # 设备类型
            'username': self.username,  # 用户名
            'ssh_port': self.ssh_port,  # SSH端口
            'group_id': self.group_id,  # 分组ID
            'group_name': self.group.name if self.group else None,  # 分组名称
            'vendor': self.vendor,  # 厂商
            'model': self.model,  # 型号
            'serial_number': self.serial_number,  # 序列号
            'os_version': self.os_version,  # 系统版本
            'location': self.location,  # 位置
            'status': self.status,  # 状态
            'last_seen': self.last_seen.isoformat() if self.last_seen else None,  # 最后在线时间
            'priority': self.priority,  # 优先级
            'monitor_enabled': self.monitor_enabled,  # 监控启用
            'alert_enabled': self.alert_enabled,  # 告警启用
            'created_at': self.created_at.isoformat() if self.created_at else None,  # 创建时间
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,  # 更新时间
        }

        # 仅在明确需要时返回加密后的密码
        if include_password:  # 如果需要包含密码
            data['password'] = self.password  # 加密后的密码
            data['enable_password'] = self.enable_password  # 加密后的Enable密码

        return data


class MonitoringData(db.Model):
    """监控数据表 - 存储设备性能监控数据"""

    __tablename__ = 'monitoring_data'  # 数据表名称

    # 主键
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)  # 记录ID（自增主键）

    # 关联设备
    device_id = db.Column(db.Integer, db.ForeignKey('devices.id'), nullable=False)  # 设备ID

    # 性能指标
    cpu_usage = db.Column(db.Float)  # CPU使用率（百分比）
    memory_usage = db.Column(db.Float)  # 内存使用率（百分比）
    temperature = db.Column(db.Float)  # 温度（摄氏度）
    fan_status = db.Column(db.String(50))  # 风扇状态
    power_supply_status = db.Column(db.String(50))  # 电源状态

    # 接口流量统计
    interface_stats = db.Column(db.JSON)  # 接口流量统计（JSON格式）

    # 系统信息
    uptime = db.Column(db.String(100))  # 系统运行时间
    version = db.Column(db.String(100))  # 系统版本

    # 原始数据
    raw_data = db.Column(db.Text)  # 原始监控数据（用于调试）

    # 时间戳
    collected_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)  # 采集时间（索引）

    # 索引定义
    __table_args__ = (
        Index('idx_monitoring_device_time', 'device_id', 'collected_at'),  # 设备+时间复合索引
    )

    def to_dict(self):
        """转换为字典格式"""
        return {
            'id': self.id,  # 记录ID
            'device_id': self.device_id,  # 设备ID
            'cpu_usage': self.cpu_usage,  # CPU使用率
            'memory_usage': self.memory_usage,  # 内存使用率
            'temperature': self.temperature,  # 温度
            'fan_status': self.fan_status,  # 风扇状态
            'power_supply_status': self.power_supply_status,  # 电源状态
            'interface_stats': self.interface_stats,  # 接口统计
            'uptime': self.uptime,  # 运行时间
            'version': self.version,  # 版本
            'collected_at': self.collected_at.isoformat() if self.collected_at else None,  # 采集时间
        }


class AlertRecord(db.Model):
    """告警记录表 - 存储设备告警历史"""

    __tablename__ = 'alert_records'  # 数据表名称

    # 主键
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)  # 告警ID（自增主键）

    # 关联设备
    device_id = db.Column(db.Integer, db.ForeignKey('devices.id'), nullable=False)  # 设备ID

    # 告警信息
    alert_type = db.Column(db.String(50), nullable=False)  # 告警类型：cpu/memory/temperature/interface/device_down
    severity = db.Column(db.String(20), nullable=False)  # 严重程度：warning/critical
    metric_name = db.Column(db.String(100))  # 指标名称
    metric_value = db.Column(db.Float)  # 指标值
    threshold = db.Column(db.Float)  # 阈值
    message = db.Column(db.Text, nullable=False)  # 告警消息

    # 状态信息
    status = db.Column(db.String(20), default='active')  # 状态：active/resolved/acknowledged
    resolved_at = db.Column(db.DateTime)  # 解决时间
    acknowledged_at = db.Column(db.DateTime)  # 确认时间
    acknowledged_by = db.Column(db.String(100))  # 确认人

    # 通知信息
    notified = db.Column(db.Boolean, default=False)  # 是否已通知
    notification_sent_at = db.Column(db.DateTime)  # 通知发送时间

    # 时间戳
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)  # 创建时间（索引）
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)  # 更新时间

    # 索引定义
    __table_args__ = (
        Index('idx_alert_device_status', 'device_id', 'status'),  # 设备+状态复合索引
        Index('idx_alert_type_severity', 'alert_type', 'severity'),  # 类型+严重程度复合索引
    )

    def to_dict(self):
        """转换为字典格式"""
        return {
            'id': self.id,  # 告警ID
            'device_id': self.device_id,  # 设备ID
            'device_ip': self.device.ip_address if self.device else None,  # 设备IP
            'device_hostname': self.device.hostname if self.device else None,  # 设备主机名
            'alert_type': self.alert_type,  # 告警类型
            'severity': self.severity,  # 严重程度
            'metric_name': self.metric_name,  # 指标名称
            'metric_value': self.metric_value,  # 指标值
            'threshold': self.threshold,  # 阈值
            'message': self.message,  # 告警消息
            'status': self.status,  # 状态
            'resolved_at': self.resolved_at.isoformat() if self.resolved_at else None,  # 解决时间
            'acknowledged_at': self.acknowledged_at.isoformat() if self.acknowledged_at else None,  # 确认时间
            'acknowledged_by': self.acknowledged_by,  # 确认人
            'notified': self.notified,  # 是否通知
            'notification_sent_at': self.notification_sent_at.isoformat() if self.notification_sent_at else None,  # 通知时间
            'created_at': self.created_at.isoformat() if self.created_at else None,  # 创建时间
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,  # 更新时间
        }


class CommandHistory(db.Model):
    """命令执行历史表 - 记录所有设备命令执行历史"""

    __tablename__ = 'command_history'  # 数据表名称

    # 主键
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)  # 历史ID（自增主键）

    # 关联设备
    device_id = db.Column(db.Integer, db.ForeignKey('devices.id'), nullable=False)  # 设备ID

    # 命令信息
    command_type = db.Column(db.String(50), nullable=False)  # 命令类型：manual/ai_generated/inspection/troubleshoot
    command = db.Column(db.Text, nullable=False)  # 执行的命令
    description = db.Column(db.String(500))  # 命令描述

    # 执行结果
    output = db.Column(db.Text)  # 命令输出
    error = db.Column(db.Text)  # 错误信息
    execution_status = db.Column(db.String(20), default='success')  # 执行状态：success/failed/timeout
    execution_time = db.Column(db.Float)  # 执行耗时（秒）

    # AI相关信息（如果是AI生成的命令）
    ai_prompt = db.Column(db.Text)  # AI提示词
    ai_model = db.Column(db.String(100))  # 使用的AI模型

    # 用户信息
    executed_by = db.Column(db.String(100))  # 执行人
    user_confirmed = db.Column(db.Boolean, default=False)  # 用户是否确认执行

    # 时间戳
    executed_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)  # 执行时间（索引）

    # 索引定义
    __table_args__ = (
        Index('idx_command_device_time', 'device_id', 'executed_at'),  # 设备+时间复合索引
        Index('idx_command_type', 'command_type'),  # 命令类型索引
    )

    def to_dict(self):
        """转换为字典格式"""
        return {
            'id': self.id,  # 历史ID
            'device_id': self.device_id,  # 设备ID
            'device_ip': self.device.ip_address if self.device else None,  # 设备IP
            'device_hostname': self.device.hostname if self.device else None,  # 设备主机名
            'command_type': self.command_type,  # 命令类型
            'command': self.command,  # 命令
            'description': self.description,  # 描述
            'output': self.output,  # 输出
            'error': self.error,  # 错误
            'execution_status': self.execution_status,  # 执行状态
            'execution_time': self.execution_time,  # 执行耗时
            'ai_prompt': self.ai_prompt,  # AI提示词
            'ai_model': self.ai_model,  # AI模型
            'executed_by': self.executed_by,  # 执行人
            'user_confirmed': self.user_confirmed,  # 用户确认
            'executed_at': self.executed_at.isoformat() if self.executed_at else None,  # 执行时间
        }


class InspectionReport(db.Model):
    """巡检报告表 - 存储AI巡检报告"""

    __tablename__ = 'inspection_reports'  # 数据表名称

    # 主键
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)  # 报告ID（自增主键）

    # 报告信息
    title = db.Column(db.String(255), nullable=False)  # 报告标题
    report_type = db.Column(db.String(50), default='auto')  # 报告类型：auto/manual/scheduled
    device_ids = db.Column(db.JSON)  # 巡检的设备ID列表（JSON数组）

    # 执行信息
    total_devices = db.Column(db.Integer, default=0)  # 巡检设备总数
    success_devices = db.Column(db.Integer, default=0)  # 成功设备数
    failed_devices = db.Column(db.Integer, default=0)  # 失败设备数
    execution_time = db.Column(db.Float)  # 执行总耗时（秒）

    # 文件信息
    raw_file_path = db.Column(db.String(500))  # 原始数据文件路径
    analysis_file_path = db.Column(db.String(500))  # AI分析报告文件路径
    file_size = db.Column(db.Integer)  # 文件大小（字节）

    # AI分析结果摘要
    summary = db.Column(db.Text)  # 报告摘要
    critical_issues = db.Column(db.JSON)  # 严重问题列表（JSON数组）
    warnings = db.Column(db.JSON)  # 警告列表（JSON数组）
    recommendations = db.Column(db.JSON)  # 建议列表（JSON数组）
    health_score = db.Column(db.Integer)  # 健康评分（0-100）

    # 状态信息
    status = db.Column(db.String(20), default='pending')  # 状态：pending/running/completed/failed
    progress = db.Column(db.Integer, default=0)  # 进度（0-100）
    error_message = db.Column(db.Text)  # 错误信息

    # 用户信息
    created_by = db.Column(db.String(100))  # 创建人
    ai_model = db.Column(db.String(100))  # 使用的AI模型

    # 时间戳
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)  # 创建时间（索引）
    started_at = db.Column(db.DateTime)  # 开始时间
    completed_at = db.Column(db.DateTime)  # 完成时间

    # 索引定义
    __table_args__ = (
        Index('idx_report_status_time', 'status', 'created_at'),  # 状态+时间复合索引
    )

    def to_dict(self):
        """转换为字典格式"""
        return {
            'id': self.id,  # 报告ID
            'title': self.title,  # 标题
            'report_type': self.report_type,  # 报告类型
            'device_ids': self.device_ids,  # 设备ID列表
            'total_devices': self.total_devices,  # 总设备数
            'success_devices': self.success_devices,  # 成功数
            'failed_devices': self.failed_devices,  # 失败数
            'execution_time': self.execution_time,  # 执行耗时
            'raw_file_path': self.raw_file_path,  # 原始文件路径
            'analysis_file_path': self.analysis_file_path,  # 分析文件路径
            'file_size': self.file_size,  # 文件大小
            'summary': self.summary,  # 摘要
            'critical_issues': self.critical_issues,  # 严重问题
            'warnings': self.warnings,  # 警告
            'recommendations': self.recommendations,  # 建议
            'health_score': self.health_score,  # 健康评分
            'status': self.status,  # 状态
            'progress': self.progress,  # 进度
            'error_message': self.error_message,  # 错误信息
            'created_by': self.created_by,  # 创建人
            'ai_model': self.ai_model,  # AI模型
            'created_at': self.created_at.isoformat() if self.created_at else None,  # 创建时间
            'started_at': self.started_at.isoformat() if self.started_at else None,  # 开始时间
            'completed_at': self.completed_at.isoformat() if self.completed_at else None,  # 完成时间
        }


class AIConfig(db.Model):
    """AI配置表 - 存储AI模型配置信息"""

    __tablename__ = 'ai_configs'  # 数据表名称

    # 主键
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)  # 配置ID（自增主键）

    # 配置信息
    provider = db.Column(db.String(50), nullable=False)  # AI提供商：siliconflow/openai/deepseek/custom
    is_active = db.Column(db.Boolean, default=False)  # 是否为当前活动配置
    config_name = db.Column(db.String(100), nullable=False)  # 配置名称

    # API配置
    api_key = db.Column(db.Text, nullable=False)  # API密钥（加密存储）
    base_url = db.Column(db.String(500), nullable=False)  # API基础URL
    model_name = db.Column(db.String(100), nullable=False)  # 模型名称
    temperature = db.Column(db.Float, default=0.7)  # 温度参数（0.0-2.0）
    max_tokens = db.Column(db.Integer, default=4096)  # 最大令牌数
    timeout = db.Column(db.Integer, default=60)  # 请求超时（秒）

    # 额外配置（JSON格式）
    extra_params = db.Column(db.JSON)  # 额外参数

    # 连接测试
    last_test_status = db.Column(db.String(20))  # 最后测试状态：success/failed
    last_test_time = db.Column(db.DateTime)  # 最后测试时间
    last_test_message = db.Column(db.Text)  # 最后测试消息

    # 使用统计
    total_requests = db.Column(db.Integer, default=0)  # 总请求数
    total_tokens = db.Column(db.Integer, default=0)  # 总令牌数

    # 时间戳
    created_at = db.Column(db.DateTime, default=datetime.utcnow)  # 创建时间
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)  # 更新时间

    def to_dict(self, include_api_key=False):
        """
        转换为字典格式
        Args:
            include_api_key: 是否包含API密钥（默认不包含）
        """
        data = {
            'id': self.id,  # 配置ID
            'provider': self.provider,  # 提供商
            'is_active': self.is_active,  # 是否活动
            'config_name': self.config_name,  # 配置名称
            'base_url': self.base_url,  # 基础URL
            'model_name': self.model_name,  # 模型名称
            'temperature': self.temperature,  # 温度
            'max_tokens': self.max_tokens,  # 最大令牌数
            'timeout': self.timeout,  # 超时
            'extra_params': self.extra_params,  # 额外参数
            'last_test_status': self.last_test_status,  # 测试状态
            'last_test_time': self.last_test_time.isoformat() if self.last_test_time else None,  # 测试时间
            'last_test_message': self.last_test_message,  # 测试消息
            'total_requests': self.total_requests,  # 总请求数
            'total_tokens': self.total_tokens,  # 总令牌数
            'created_at': self.created_at.isoformat() if self.created_at else None,  # 创建时间
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,  # 更新时间
        }

        # 仅在明确需要时返回加密后的API密钥
        if include_api_key:  # 如果需要包含API密钥
            data['api_key'] = self.api_key  # 加密后的API密钥

        return data


def init_db(app):
    """
    初始化数据库
    创建所有表结构并添加默认数据
    Args:
        app: Flask应用实例
    """
    with app.app_context():  # 在应用上下文中执行
        # 创建所有表
        db.create_all()  # 创建数据库表
        print("[数据库] 数据库表创建完成")  # 输出提示信息

        # 添加默认设备分组（如果不存在）
        if DeviceGroup.query.count() == 0:  # 检查分组表是否为空
            default_groups = [  # 默认分组列表
                DeviceGroup(name='默认分组', group_type='custom', description='系统默认分组', color='#3498db'),
                DeviceGroup(name='核心设备', group_type='priority', description='核心网络设备', color='#e74c3c'),
                DeviceGroup(name='接入设备', group_type='priority', description='接入层设备', color='#2ecc71'),
                DeviceGroup(name='机房A', group_type='region', description='A机房设备', color='#f39c12'),
                DeviceGroup(name='机房B', group_type='region', description='B机房设备', color='#9b59b6'),
            ]
            for group in default_groups:  # 遍历默认分组
                db.session.add(group)  # 添加到会话
            db.session.commit()  # 提交到数据库
            print("[数据库] 默认设备分组创建完成")  # 输出提示信息

        # 添加默认AI配置（硅基流动）
        if AIConfig.query.count() == 0:  # 检查AI配置表是否为空
            from config import Config  # 导入配置类
            from modules.encryption import get_encryption_manager  # 导入加密管理器

            encryption_manager = get_encryption_manager()  # 获取加密管理器实例

            default_ai_config = AIConfig(  # 创建默认AI配置
                provider='siliconflow',  # 提供商
                is_active=True,  # 设为活动配置
                config_name='硅基流动默认配置',  # 配置名称
                api_key=encryption_manager.encrypt(Config.SILICONFLOW_API_KEY) if Config.SILICONFLOW_API_KEY else '',  # 加密API密钥
                base_url=Config.SILICONFLOW_BASE_URL,  # 基础URL
                model_name=Config.SILICONFLOW_MODEL,  # 模型名称
                temperature=Config.SILICONFLOW_TEMPERATURE,  # 温度
            )
            db.session.add(default_ai_config)  # 添加到会话
            db.session.commit()  # 提交到数据库
            print("[数据库] 默认AI配置创建完成")  # 输出提示信息