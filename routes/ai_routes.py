# -*- coding: utf-8 -*-
"""
AI功能路由模块
提供AI配置管理、命令生成等API
"""
from flask import Blueprint, request, jsonify  # Flask组件
from modules.database import db, AIConfig  # 数据库模型
from modules.encryption import get_encryption_manager  # 加密管理器
from datetime import datetime  # 日期时间处理

# 创建蓝图
ai_bp = Blueprint('ai', __name__)  # AI功能蓝图

# 获取加密管理器
encryption_manager = get_encryption_manager()  # 全局加密管理器实例


@ai_bp.route('/configs', methods=['GET'])
def get_ai_configs():
    """获取所有AI配置列表"""
    try:
        configs = AIConfig.query.order_by(AIConfig.is_active.desc(), AIConfig.created_at.desc()).all()  # 查询所有配置
        return jsonify({  # 返回JSON响应
            'success': True,  # 成功标志
            'data': [config.to_dict() for config in configs]  # 配置列表（不包含API密钥）
        }), 200  # HTTP状态码200

    except Exception as e:  # 捕获所有异常
        return jsonify({  # 返回错误响应
            'success': False,  # 失败标志
            'message': f'获取AI配置失败: {str(e)}'  # 错误消息
        }), 500  # HTTP状态码500


@ai_bp.route('/configs/active', methods=['GET'])
def get_active_config():
    """获取当前活动的AI配置"""
    try:
        active_config = AIConfig.query.filter_by(is_active=True).first()  # 查询活动配置

        if not active_config:  # 如果没有活动配置
            return jsonify({  # 返回响应
                'success': False,  # 失败标志
                'message': '未找到活动的AI配置，请先配置AI模型'  # 错误消息
            }), 404  # HTTP状态码404

        return jsonify({  # 返回JSON响应
            'success': True,  # 成功标志
            'data': active_config.to_dict()  # 活动配置
        }), 200  # HTTP状态码200

    except Exception as e:  # 捕获所有异常
        return jsonify({  # 返回错误响应
            'success': False,  # 失败标志
            'message': f'获取活动配置失败: {str(e)}'  # 错误消息
        }), 500  # HTTP状态码500


@ai_bp.route('/configs', methods=['POST'])
def create_ai_config():
    """创建新的AI配置"""
    try:
        data = request.get_json()  # 获取JSON数据

        # 验证必填字段
        required_fields = ['provider', 'config_name', 'api_key', 'base_url', 'model_name']  # 必填字段
        for field in required_fields:  # 遍历必填字段
            if field not in data or not data[field]:  # 如果字段缺失
                return jsonify({  # 返回错误响应
                    'success': False,  # 失败标志
                    'message': f'缺少必填字段: {field}'  # 错误消息
                }), 400  # HTTP状态码400

        # 如果设置为活动配置，需要先取消其他配置的活动状态
        if data.get('is_active', False):  # 如果设为活动
            AIConfig.query.update({'is_active': False})  # 取消其他配置的活动状态

        # 加密API密钥
        encrypted_api_key = encryption_manager.encrypt(data['api_key'])  # 加密API密钥

        # 创建配置
        config = AIConfig(  # 创建配置实例
            provider=data['provider'],  # 提供商
            config_name=data['config_name'],  # 配置名称
            api_key=encrypted_api_key,  # 加密后的API密钥
            base_url=data['base_url'],  # 基础URL
            model_name=data['model_name'],  # 模型名称
            temperature=data.get('temperature', 0.7),  # 温度（默认0.7）
            max_tokens=data.get('max_tokens', 4096),  # 最大令牌数（默认4096）
            timeout=data.get('timeout', 60),  # 超时（默认60秒）
            is_active=data.get('is_active', False),  # 是否活动（默认False）
            extra_params=data.get('extra_params'),  # 额外参数
        )

        # 保存到数据库
        db.session.add(config)  # 添加到会话
        db.session.commit()  # 提交到数据库

        return jsonify({  # 返回成功响应
            'success': True,  # 成功标志
            'message': 'AI配置创建成功',  # 成功消息
            'data': config.to_dict()  # 配置详情
        }), 201  # HTTP状态码201

    except Exception as e:  # 捕获所有异常
        db.session.rollback()  # 回滚事务
        return jsonify({  # 返回错误响应
            'success': False,  # 失败标志
            'message': f'创建AI配置失败: {str(e)}'  # 错误消息
        }), 500  # HTTP状态码500


@ai_bp.route('/configs/<int:config_id>/activate', methods=['POST'])
def activate_config(config_id):
    """
    激活指定的AI配置
    Args:
        config_id: 配置ID
    """
    try:
        # 取消所有配置的活动状态
        AIConfig.query.update({'is_active': False})  # 更新所有配置

        # 激活指定配置
        config = AIConfig.query.get_or_404(config_id)  # 查询配置
        config.is_active = True  # 设为活动
        config.updated_at = datetime.utcnow()  # 更新时间

        # 保存到数据库
        db.session.commit()  # 提交到数据库

        return jsonify({  # 返回成功响应
            'success': True,  # 成功标志
            'message': 'AI配置已激活',  # 成功消息
            'data': config.to_dict()  # 配置详情
        }), 200  # HTTP状态码200

    except Exception as e:  # 捕获所有异常
        db.session.rollback()  # 回滚事务
        return jsonify({  # 返回错误响应
            'success': False,  # 失败标志
            'message': f'激活AI配置失败: {str(e)}'  # 错误消息
        }), 500  # HTTP状态码500


@ai_bp.route('/generate-command', methods=['POST'])
def generate_command():
    """
    AI命令生成接口
    根据自然语言描述生成设备命令
    """
    try:
        data = request.get_json()  # 获取JSON数据

        # 验证必填字段
        if 'prompt' not in data or not data['prompt']:  # 如果缺少提示词
            return jsonify({  # 返回错误响应
                'success': False,  # 失败标志
                'message': '缺少必填字段: prompt'  # 错误消息
            }), 400  # HTTP状态码400

        # 获取活动的AI配置
        active_config = AIConfig.query.filter_by(is_active=True).first()  # 查询活动配置
        if not active_config:  # 如果没有活动配置
            return jsonify({  # 返回错误响应
                'success': False,  # 失败标志
                'message': '未找到活动的AI配置'  # 错误消息
            }), 400  # HTTP状态码400

        # TODO: 实现AI命令生成逻辑（调用AI API）
        # 这里先返回模拟数据，后续实现完整功能
        return jsonify({  # 返回模拟响应
            'success': True,  # 成功标志
            'message': 'AI命令生成功能开发中',  # 提示消息
            'data': {  # 生成的命令
                'prompt': data['prompt'],  # 用户提示词
                'command': '# AI生成的命令将在此显示',  # 生成的命令（模拟）
                'device_type': data.get('device_type', 'cisco_ios'),  # 设备类型
                'explanation': 'AI命令生成功能正在开发中...',  # 命令说明
            }
        }), 200  # HTTP状态码200

    except Exception as e:  # 捕获所有异常
        return jsonify({  # 返回错误响应
            'success': False,  # 失败标志
            'message': f'生成命令失败: {str(e)}'  # 错误消息
        }), 500  # HTTP状态码500