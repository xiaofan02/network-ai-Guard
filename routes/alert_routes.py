# -*- coding: utf-8 -*-
"""
告警路由模块
提供告警记录查询、确认、统计等API
"""
from flask import Blueprint, request, jsonify  # Flask组件
from modules.database import db, AlertRecord  # 数据库模型
from datetime import datetime, timedelta  # 日期时间处理

# 创建蓝图
alert_bp = Blueprint('alert', __name__)  # 告警蓝图


@alert_bp.route('/', methods=['GET'])
def get_alerts():
    """
    获取告警列表
    支持分页、筛选
    """
    try:
        # 获取查询参数
        page = request.args.get('page', 1, type=int)  # 页码
        per_page = request.args.get('per_page', 20, type=int)  # 每页数量
        status = request.args.get('status')  # 状态筛选
        severity = request.args.get('severity')  # 严重程度筛选
        device_id = request.args.get('device_id', type=int)  # 设备ID筛选

        # 构建查询
        query = AlertRecord.query  # 基础查询

        # 应用筛选条件
        if status:  # 状态筛选
            query = query.filter_by(status=status)  # 按状态筛选
        if severity:  # 严重程度筛选
            query = query.filter_by(severity=severity)  # 按严重程度筛选
        if device_id:  # 设备筛选
            query = query.filter_by(device_id=device_id)  # 按设备筛选

        # 排序
        query = query.order_by(AlertRecord.created_at.desc())  # 按创建时间倒序

        # 分页
        pagination = query.paginate(page=page, per_page=per_page, error_out=False)  # 执行分页

        return jsonify({  # 返回JSON响应
            'success': True,  # 成功标志
            'data': [alert.to_dict() for alert in pagination.items],  # 告警列表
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
            'message': f'获取告警列表失败: {str(e)}'  # 错误消息
        }), 500  # HTTP状态码500


@alert_bp.route('/statistics', methods=['GET'])
def get_alert_statistics():
    """获取告警统计数据"""
    try:
        # 按状态统计
        active_count = AlertRecord.query.filter_by(status='active').count()  # 活动告警数
        resolved_count = AlertRecord.query.filter_by(status='resolved').count()  # 已解决告警数
        acknowledged_count = AlertRecord.query.filter_by(status='acknowledged').count()  # 已确认告警数

        # 按严重程度统计
        warning_count = AlertRecord.query.filter_by(severity='warning').count()  # 警告数
        critical_count = AlertRecord.query.filter_by(severity='critical').count()  # 严重数

        return jsonify({  # 返回JSON响应
            'success': True,  # 成功标志
            'data': {  # 统计数据
                'by_status': {  # 按状态
                    'active': active_count,  # 活动
                    'resolved': resolved_count,  # 已解决
                    'acknowledged': acknowledged_count,  # 已确认
                },
                'by_severity': {  # 按严重程度
                    'warning': warning_count,  # 警告
                    'critical': critical_count,  # 严重
                }
            }
        }), 200  # HTTP状态码200

    except Exception as e:  # 捕获所有异常
        return jsonify({  # 返回错误响应
            'success': False,  # 失败标志
            'message': f'获取告警统计失败: {str(e)}'  # 错误消息
        }), 500  # HTTP状态码500