# -*- coding: utf-8 -*-
"""
设备管理路由模块
提供设备增删改查、分组管理等RESTful API
"""
from flask import Blueprint, request, jsonify  # Flask组件
from modules.database import db, Device, DeviceGroup  # 数据库模型
from modules.encryption import get_encryption_manager  # 加密管理器
from datetime import datetime  # 日期时间处理

# 创建蓝图
device_bp = Blueprint('device', __name__)  # 设备管理蓝图

# 获取加密管理器
encryption_manager = get_encryption_manager()  # 全局加密管理器实例


@device_bp.route('/', methods=['GET'])
def get_devices():
    """
    获取设备列表
    支持分页、筛选、搜索
    """
    try:
        # 获取查询参数
        page = request.args.get('page', 1, type=int)  # 页码（默认1）
        per_page = request.args.get('per_page', 20, type=int)  # 每页数量（默认20）
        group_id = request.args.get('group_id', type=int)  # 分组ID筛选
        status = request.args.get('status')  # 状态筛选
        search = request.args.get('search')  # 搜索关键词

        # 构建查询
        query = Device.query  # 基础查询

        # 应用筛选条件
        if group_id:  # 如果指定分组
            query = query.filter_by(group_id=group_id)  # 按分组筛选

        if status:  # 如果指定状态
            query = query.filter_by(status=status)  # 按状态筛选

        if search:  # 如果有搜索关键词
            search_pattern = f'%{search}%'  # 模糊搜索模式
            query = query.filter(  # 多字段模糊搜索
                db.or_(  # 或条件
                    Device.hostname.like(search_pattern),  # 主机名搜索
                    Device.ip_address.like(search_pattern),  # IP地址搜索
                    Device.location.like(search_pattern),  # 位置搜索
                )
            )

        # 排序
        query = query.order_by(Device.priority.asc(), Device.created_at.desc())  # 优先级升序，创建时间降序

        # 分页
        pagination = query.paginate(page=page, per_page=per_page, error_out=False)  # 执行分页查询

        # 构建响应
        return jsonify({  # 返回JSON响应
            'success': True,  # 成功标志
            'data': [device.to_dict() for device in pagination.items],  # 设备列表
            'pagination': {  # 分页信息
                'page': page,  # 当前页
                'per_page': per_page,  # 每页数量
                'total': pagination.total,  # 总记录数
                'pages': pagination.pages,  # 总页数
            }
        }), 200  # HTTP状态码200

    except Exception as e:  # 捕获所有异常
        return jsonify({  # 返回错误响应
            'success': False,  # 失败标志
            'message': f'获取设备列表失败: {str(e)}'  # 错误消息
        }), 500  # HTTP状态码500


@device_bp.route('/<int:device_id>', methods=['GET'])
def get_device(device_id):
    """
    获取单个设备详情
    Args:
        device_id: 设备ID
    """
    try:
        device = Device.query.get_or_404(device_id)  # 查询设备（不存在返回404）
        return jsonify({  # 返回JSON响应
            'success': True,  # 成功标志
            'data': device.to_dict()  # 设备详情
        }), 200  # HTTP状态码200

    except Exception as e:  # 捕获所有异常
        return jsonify({  # 返回错误响应
            'success': False,  # 失败标志
            'message': f'获取设备详情失败: {str(e)}'  # 错误消息
        }), 500  # HTTP状态码500


@device_bp.route('/', methods=['POST'])
def create_device():
    """
    创建新设备
    请求体需包含：ip_address, device_type, username, password等
    """
    try:
        data = request.get_json()  # 获取JSON数据

        # 验证必填字段
        required_fields = ['ip_address', 'device_type', 'username', 'password']  # 必填字段列表
        for field in required_fields:  # 遍历必填字段
            if field not in data or not data[field]:  # 如果字段缺失或为空
                return jsonify({  # 返回错误响应
                    'success': False,  # 失败标志
                    'message': f'缺少必填字段: {field}'  # 错误消息
                }), 400  # HTTP状态码400

        # 检查IP地址是否已存在
        existing_device = Device.query.filter_by(ip_address=data['ip_address']).first()  # 查询IP是否存在
        if existing_device:  # 如果IP已存在
            return jsonify({  # 返回错误响应
                'success': False,  # 失败标志
                'message': f'设备IP地址已存在: {data["ip_address"]}'  # 错误消息
            }), 400  # HTTP状态码400

        # 加密密码
        encrypted_password = encryption_manager.encrypt(data['password'])  # 加密SSH密码
        encrypted_enable_password = None  # Enable密码（可选）
        if data.get('enable_password'):  # 如果提供了Enable密码
            encrypted_enable_password = encryption_manager.encrypt(data['enable_password'])  # 加密Enable密码

        # 创建设备对象
        device = Device(  # 创建设备实例
            ip_address=data['ip_address'],  # IP地址
            device_type=data['device_type'],  # 设备类型
            username=data['username'],  # SSH用户名
            password=encrypted_password,  # 加密后的密码
            enable_password=encrypted_enable_password,  # 加密后的Enable密码
            ssh_port=data.get('ssh_port', 22),  # SSH端口（默认22）
            group_id=data.get('group_id'),  # 分组ID（可选）
            hostname=data.get('hostname'),  # 主机名（可选）
            vendor=data.get('vendor'),  # 厂商（可选）
            model=data.get('model'),  # 型号（可选）
            location=data.get('location'),  # 位置（可选）
            priority=data.get('priority', 3),  # 优先级（默认3-低）
            monitor_enabled=data.get('monitor_enabled', True),  # 监控启用（默认True）
            alert_enabled=data.get('alert_enabled', True),  # 告警启用（默认True）
        )

        # 保存到数据库
        db.session.add(device)  # 添加到会话
        db.session.commit()  # 提交到数据库

        return jsonify({  # 返回成功响应
            'success': True,  # 成功标志
            'message': '设备创建成功',  # 成功消息
            'data': device.to_dict()  # 设备详情
        }), 201  # HTTP状态码201（已创建）

    except Exception as e:  # 捕获所有异常
        db.session.rollback()  # 回滚事务
        return jsonify({  # 返回错误响应
            'success': False,  # 失败标志
            'message': f'创建设备失败: {str(e)}'  # 错误消息
        }), 500  # HTTP状态码500


@device_bp.route('/<int:device_id>', methods=['PUT'])
def update_device(device_id):
    """
    更新设备信息
    Args:
        device_id: 设备ID
    """
    try:
        device = Device.query.get_or_404(device_id)  # 查询设备
        data = request.get_json()  # 获取JSON数据

        # 更新基本信息
        if 'hostname' in data:  # 如果提供主机名
            device.hostname = data['hostname']  # 更新主机名
        if 'device_type' in data:  # 如果提供设备类型
            device.device_type = data['device_type']  # 更新设备类型
        if 'username' in data:  # 如果提供用户名
            device.username = data['username']  # 更新用户名
        if 'ssh_port' in data:  # 如果提供SSH端口
            device.ssh_port = data['ssh_port']  # 更新SSH端口
        if 'group_id' in data:  # 如果提供分组ID
            device.group_id = data['group_id']  # 更新分组ID
        if 'vendor' in data:  # 如果提供厂商
            device.vendor = data['vendor']  # 更新厂商
        if 'model' in data:  # 如果提供型号
            device.model = data['model']  # 更新型号
        if 'location' in data:  # 如果提供位置
            device.location = data['location']  # 更新位置
        if 'priority' in data:  # 如果提供优先级
            device.priority = data['priority']  # 更新优先级
        if 'monitor_enabled' in data:  # 如果提供监控启用
            device.monitor_enabled = data['monitor_enabled']  # 更新监控启用
        if 'alert_enabled' in data:  # 如果提供告警启用
            device.alert_enabled = data['alert_enabled']  # 更新告警启用

        # 更新密码（如果提供）
        if 'password' in data and data['password']:  # 如果提供新密码
            device.password = encryption_manager.encrypt(data['password'])  # 加密并更新密码
        if 'enable_password' in data and data['enable_password']:  # 如果提供新Enable密码
            device.enable_password = encryption_manager.encrypt(data['enable_password'])  # 加密并更新Enable密码

        # 更新时间戳
        device.updated_at = datetime.utcnow()  # 更新时间

        # 保存到数据库
        db.session.commit()  # 提交到数据库

        return jsonify({  # 返回成功响应
            'success': True,  # 成功标志
            'message': '设备更新成功',  # 成功消息
            'data': device.to_dict()  # 设备详情
        }), 200  # HTTP状态码200

    except Exception as e:  # 捕获所有异常
        db.session.rollback()  # 回滚事务
        return jsonify({  # 返回错误响应
            'success': False,  # 失败标志
            'message': f'更新设备失败: {str(e)}'  # 错误消息
        }), 500  # HTTP状态码500


@device_bp.route('/<int:device_id>', methods=['DELETE'])
def delete_device(device_id):
    """
    删除设备
    Args:
        device_id: 设备ID
    """
    try:
        device = Device.query.get_or_404(device_id)  # 查询设备

        # 删除设备（级联删除关联的监控数据、告警记录等）
        db.session.delete(device)  # 删除设备
        db.session.commit()  # 提交到数据库

        return jsonify({  # 返回成功响应
            'success': True,  # 成功标志
            'message': '设备删除成功'  # 成功消息
        }), 200  # HTTP状态码200

    except Exception as e:  # 捕获所有异常
        db.session.rollback()  # 回滚事务
        return jsonify({  # 返回错误响应
            'success': False,  # 失败标志
            'message': f'删除设备失败: {str(e)}'  # 错误消息
        }), 500  # HTTP状态码500


# ==================== 设备分组管理 ====================

@device_bp.route('/groups', methods=['GET'])
def get_groups():
    """获取所有设备分组"""
    try:
        groups = DeviceGroup.query.order_by(DeviceGroup.created_at.desc()).all()  # 查询所有分组
        return jsonify({  # 返回JSON响应
            'success': True,  # 成功标志
            'data': [group.to_dict() for group in groups]  # 分组列表
        }), 200  # HTTP状态码200

    except Exception as e:  # 捕获所有异常
        return jsonify({  # 返回错误响应
            'success': False,  # 失败标志
            'message': f'获取分组列表失败: {str(e)}'  # 错误消息
        }), 500  # HTTP状态码500


@device_bp.route('/groups', methods=['POST'])
def create_group():
    """创建新分组"""
    try:
        data = request.get_json()  # 获取JSON数据

        # 验证必填字段
        if 'name' not in data or not data['name']:  # 如果名称缺失
            return jsonify({  # 返回错误响应
                'success': False,  # 失败标志
                'message': '缺少必填字段: name'  # 错误消息
            }), 400  # HTTP状态码400

        # 创建分组
        group = DeviceGroup(  # 创建分组实例
            name=data['name'],  # 分组名称
            group_type=data.get('group_type', 'custom'),  # 分组类型（默认custom）
            description=data.get('description'),  # 描述（可选）
            color=data.get('color', '#3498db'),  # 颜色（默认蓝色）
        )

        # 保存到数据库
        db.session.add(group)  # 添加到会话
        db.session.commit()  # 提交到数据库

        return jsonify({  # 返回成功响应
            'success': True,  # 成功标志
            'message': '分组创建成功',  # 成功消息
            'data': group.to_dict()  # 分组详情
        }), 201  # HTTP状态码201

    except Exception as e:  # 捕获所有异常
        db.session.rollback()  # 回滚事务
        return jsonify({  # 返回错误响应
            'success': False,  # 失败标志
            'message': f'创建分组失败: {str(e)}'  # 错误消息
        }), 500  # HTTP状态码500