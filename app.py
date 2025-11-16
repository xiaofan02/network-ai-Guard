# -*- coding: utf-8 -*-
"""
AI-NET-Guard 主应用程序
Flask应用入口文件，负责初始化所有组件和路由
"""
import os  # 操作系统接口
import sys  # 系统参数
from flask import Flask, render_template, jsonify  # Flask核心组件
from flask_socketio import SocketIO  # WebSocket支持
from flask_cors import CORS  # 跨域支持
from config import Config  # 配置类
from modules.database import db, init_db  # 数据库实例和初始化函数

# 创建Flask应用实例
app = Flask(__name__)  # 创建Flask应用
app.config.from_object(Config)  # 加载配置

# 初始化应用配置（创建必要的目录）
Config.init_app(app)  # 初始化配置

# 初始化扩展
CORS(app)  # 启用跨域资源共享
db.init_app(app)  # 初始化数据库ORM
socketio = SocketIO(  # 初始化WebSocket
    app,  # Flask应用实例
    cors_allowed_origins=Config.SOCKETIO_CORS_ALLOWED_ORIGINS,  # 允许的跨域源
    async_mode=Config.SOCKETIO_ASYNC_MODE,  # 异步模式（gevent）
    ping_timeout=Config.SOCKETIO_PING_TIMEOUT,  # Ping超时
    ping_interval=Config.SOCKETIO_PING_INTERVAL,  # Ping间隔
)

# 导入路由蓝图（延迟导入避免循环依赖）
def register_blueprints():
    """注册所有路由蓝图"""
    from routes.device_routes import device_bp  # 设备管理路由
    from routes.monitor_routes import monitor_bp  # 监控路由
    from routes.ai_routes import ai_bp  # AI功能路由
    from routes.alert_routes import alert_bp  # 告警路由
    from routes.report_routes import report_bp  # 报告路由

    app.register_blueprint(device_bp, url_prefix='/api/devices')  # 注册设备路由
    app.register_blueprint(monitor_bp, url_prefix='/api/monitor')  # 注册监控路由
    app.register_blueprint(ai_bp, url_prefix='/api/ai')  # 注册AI路由
    app.register_blueprint(alert_bp, url_prefix='/api/alerts')  # 注册告警路由
    app.register_blueprint(report_bp, url_prefix='/api/reports')  # 注册报告路由

    print("[应用] 路由蓝图注册完成")  # 输出提示信息


# 主页路由
@app.route('/')
def index():
    """渲染主页"""
    return render_template('index.html')  # 返回主页模板


# 健康检查路由
@app.route('/api/health')
def health_check():
    """
    健康检查接口
    用于监控系统是否正常运行
    """
    return jsonify({  # 返回JSON响应
        'status': 'healthy',  # 状态：健康
        'version': '1.0.0',  # 版本号
        'message': 'AI-NET-Guard is running',  # 消息
    }), 200  # HTTP状态码200


# 系统信息路由
@app.route('/api/system/info')
def system_info():
    """
    获取系统信息
    返回应用版本、配置等信息
    """
    import json  # JSON处理
    from pathlib import Path  # 路径操作

    # 读取版本信息
    version_file = Path(__file__).parent / 'version.json'  # 版本文件路径
    version_data = {}  # 版本数据
    if version_file.exists():  # 如果版本文件存在
        with open(version_file, 'r', encoding='utf-8') as f:  # 打开文件
            version_data = json.load(f)  # 加载JSON数据

    return jsonify({  # 返回JSON响应
        'version': version_data.get('version', '1.0.0'),  # 版本号
        'codename': version_data.get('codename', 'AI-NET-Guard'),  # 代号
        'slogan': version_data.get('slogan', '把网络交给AI，把周末留给自己'),  # 口号
        'stage': version_data.get('stage', 'Phase1'),  # 开发阶段
        'features': version_data.get('features', []),  # 功能列表
        'performance': version_data.get('performance', {}),  # 性能指标
    }), 200  # HTTP状态码200


# WebSocket事件处理
@socketio.on('connect')
def handle_connect():
    """处理WebSocket连接事件"""
    print("[WebSocket] 客户端已连接")  # 输出提示信息


@socketio.on('disconnect')
def handle_disconnect():
    """处理WebSocket断开事件"""
    print("[WebSocket] 客户端已断开")  # 输出提示信息


# 错误处理
@app.errorhandler(404)
def not_found(error):
    """处理404错误"""
    return jsonify({  # 返回JSON响应
        'error': 'Not Found',  # 错误类型
        'message': '请求的资源不存在',  # 错误消息
    }), 404  # HTTP状态码404


@app.errorhandler(500)
def internal_error(error):
    """处理500错误"""
    return jsonify({  # 返回JSON响应
        'error': 'Internal Server Error',  # 错误类型
        'message': '服务器内部错误',  # 错误消息
    }), 500  # HTTP状态码500


# 主程序入口
if __name__ == '__main__':
    # 注册路由蓝图
    register_blueprints()  # 注册所有路由

    # 初始化数据库
    print("[应用] 正在初始化数据库...")  # 输出提示信息
    init_db(app)  # 初始化数据库
    print("[应用] 数据库初始化完成")  # 输出提示信息

    # 打印启动信息
    print("=" * 60)  # 分隔线
    print("  ___    ___       _   _  _____ _____      ____                   _")  # ASCII艺术字
    print(" / _ \\  |_ _|     | \\ | || ____|_   _|    / ___|_   _  __ _ _ __| |")  # ASCII艺术字
    print("/ /_\\ \\  | | _____|  \\| ||  _|   | |_____| |  _| | | |/ _` | '__| |")  # ASCII艺术字
    print("|  _  |  | ||___  | |\\  || |___  | |_____| |_| | |_| | (_| | |  |_|")  # ASCII艺术字
    print("|_| |_| |___|   |_|_| \\_||_____| |_|      \\____|\\__,_|\\__,_|_|  (_)")  # ASCII艺术字
    print()  # 空行
    print("把网络交给AI，把周末留给自己")  # 项目口号
    print("=" * 60)  # 分隔线
    print(f"[应用] 运行环境: {Config.FLASK_ENV}")  # 运行环境
    print(f"[应用] 监听地址: {Config.HOST}:{Config.PORT}")  # 监听地址
    print(f"[应用] 数据库: {Config.DATABASE_PATH}")  # 数据库路径
    print(f"[应用] WebSocket: 已启用 (异步模式: {Config.SOCKETIO_ASYNC_MODE})")  # WebSocket状态
    print("=" * 60)  # 分隔线

    # 启动应用
    socketio.run(  # 使用SocketIO启动（支持WebSocket）
        app,  # Flask应用实例
        host=Config.HOST,  # 监听主机
        port=Config.PORT,  # 监听端口
        debug=Config.DEBUG,  # 调试模式
    )