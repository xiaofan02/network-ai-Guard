# -*- coding: utf-8 -*-
"""
监控路由模块
提供设备监控数据查询、实时状态更新等API
"""
from flask import Blueprint, request, jsonify  # Flask组件
from modules.database import db, Device, MonitoringData  # 数据库模型
from datetime import datetime, timedelta  # 日期时间处理
from sqlalchemy import func  # SQL函数

# 创建蓝图
monitor_bp = Blueprint('monitor', __name__)  # 监控蓝图


@monitor_bp.route('/dashboard', methods=['GET'])
def get_dashboard():
    """
    获取监控仪表盘数据
    返回设备统计、在线状态、告警统计等
    """
    try:
        # 设备总数统计
        total_devices = Device.query.count()  # 总设备数
        online_devices = Device.query.filter_by(status='online').count()  # 在线设备数
        offline_devices = Device.query.filter_by(status='offline').count()  # 离线设备数
        unknown_devices = Device.query.filter_by(status='unknown').count()  # 未知状态设备数

        # 按厂商统计
        vendor_stats = db.session.query(  # 查询厂商统计
            Device.vendor,  # 厂商
            func.count(Device.id).label('count')  # 数量
        ).group_by(Device.vendor).all()  # 按厂商分组

        # 按分组统计
        group_stats = db.session.query(  # 查询分组统计
            Device.group_id,  # 分组ID
            func.count(Device.id).label('count')  # 数量
        ).group_by(Device.group_id).all()  # 按分组分组

        # 最近24小时告警统计（简化版，后续完善）
        # alert_stats = ...

        return jsonify({  # 返回JSON响应
            'success': True,  # 成功标志
            'data': {  # 仪表盘数据
                'devices': {  # 设备统计
                    'total': total_devices,  # 总数
                    'online': online_devices,  # 在线
                    'offline': offline_devices,  # 离线
                    'unknown': unknown_devices,  # 未知
                },
                'vendor_stats': [{'vendor': v, 'count': c} for v, c in vendor_stats],  # 厂商统计
                'group_stats': [{'group_id': g, 'count': c} for g, c in group_stats],  # 分组统计
            }
        }), 200  # HTTP状态码200

    except Exception as e:  # 捕获所有异常
        return jsonify({  # 返回错误响应
            'success': False,  # 失败标志
            'message': f'获取仪表盘数据失败: {str(e)}'  # 错误消息
        }), 500  # HTTP状态码500


@monitor_bp.route('/devices/<int:device_id>/data', methods=['GET'])
def get_device_monitoring_data(device_id):
    """
    获取设备监控历史数据
    Args:
        device_id: 设备ID
    """
    try:
        # 获取查询参数
        hours = request.args.get('hours', 24, type=int)  # 时间范围（小时）
        limit = request.args.get('limit', 100, type=int)  # 数据点数量限制

        # 计算时间范围
        start_time = datetime.utcnow() - timedelta(hours=hours)  # 开始时间

        # 查询监控数据
        monitoring_data = MonitoringData.query.filter(  # 查询条件
            MonitoringData.device_id == device_id,  # 设备ID匹配
            MonitoringData.collected_at >= start_time  # 时间范围
        ).order_by(MonitoringData.collected_at.desc()).limit(limit).all()  # 排序并限制数量

        return jsonify({  # 返回JSON响应
            'success': True,  # 成功标志
            'data': [data.to_dict() for data in monitoring_data]  # 监控数据列表
        }), 200  # HTTP状态码200

    except Exception as e:  # 捕获所有异常
        return jsonify({  # 返回错误响应
            'success': False,  # 失败标志
            'message': f'获取监控数据失败: {str(e)}'  # 错误消息
        }), 500  # HTTP状态码500


@monitor_bp.route('/devices/<int:device_id>/latest', methods=['GET'])
def get_device_latest_data(device_id):
    """
    获取设备最新监控数据
    Args:
        device_id: 设备ID
    """
    try:
        # 查询最新监控数据
        latest_data = MonitoringData.query.filter_by(  # 查询条件
            device_id=device_id  # 设备ID匹配
        ).order_by(MonitoringData.collected_at.desc()).first()  # 最新一条

        if not latest_data:  # 如果没有监控数据
            return jsonify({  # 返回响应
                'success': True,  # 成功标志
                'data': None,  # 无数据
                'message': '暂无监控数据'  # 提示消息
            }), 200  # HTTP状态码200

        return jsonify({  # 返回JSON响应
            'success': True,  # 成功标志
            'data': latest_data.to_dict()  # 最新监控数据
        }), 200  # HTTP状态码200

    except Exception as e:  # 捕获所有异常
        return jsonify({  # 返回错误响应
            'success': False,  # 失败标志
            'message': f'获取最新监控数据失败: {str(e)}'  # 错误消息
        }), 500  # HTTP状态码500