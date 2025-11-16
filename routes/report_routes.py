# -*- coding: utf-8 -*-
"""
报告路由模块
提供巡检报告生成、查询、下载等API
"""
from flask import Blueprint, request, jsonify  # Flask组件
from modules.database import db, InspectionReport  # 数据库模型

# 创建蓝图
report_bp = Blueprint('report', __name__)  # 报告蓝图


@report_bp.route('/', methods=['GET'])
def get_reports():
    """
    获取巡检报告列表
    支持分页、筛选
    """
    try:
        # 获取查询参数
        page = request.args.get('page', 1, type=int)  # 页码
        per_page = request.args.get('per_page', 20, type=int)  # 每页数量
        status = request.args.get('status')  # 状态筛选

        # 构建查询
        query = InspectionReport.query  # 基础查询

        # 应用筛选条件
        if status:  # 状态筛选
            query = query.filter_by(status=status)  # 按状态筛选

        # 排序
        query = query.order_by(InspectionReport.created_at.desc())  # 按创建时间倒序

        # 分页
        pagination = query.paginate(page=page, per_page=per_page, error_out=False)  # 执行分页

        return jsonify({  # 返回JSON响应
            'success': True,  # 成功标志
            'data': [report.to_dict() for report in pagination.items],  # 报告列表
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
            'message': f'获取报告列表失败: {str(e)}'  # 错误消息
        }), 500  # HTTP状态码500


@report_bp.route('/<int:report_id>', methods=['GET'])
def get_report(report_id):
    """
    获取报告详情
    Args:
        report_id: 报告ID
    """
    try:
        report = InspectionReport.query.get_or_404(report_id)  # 查询报告
        return jsonify({  # 返回JSON响应
            'success': True,  # 成功标志
            'data': report.to_dict()  # 报告详情
        }), 200  # HTTP状态码200

    except Exception as e:  # 捕获所有异常
        return jsonify({  # 返回错误响应
            'success': False,  # 失败标志
            'message': f'获取报告详情失败: {str(e)}'  # 错误消息
        }), 500  # HTTP状态码500


@report_bp.route('/create', methods=['POST'])
def create_report():
    """
    创建新的巡检报告任务
    """
    try:
        data = request.get_json()  # 获取JSON数据

        # 验证必填字段
        if 'title' not in data or not data['title']:  # 如果缺少标题
            return jsonify({  # 返回错误响应
                'success': False,  # 失败标志
                'message': '缺少必填字段: title'  # 错误消息
            }), 400  # HTTP状态码400

        # TODO: 实现巡检报告生成逻辑
        # 这里先返回模拟数据
        return jsonify({  # 返回模拟响应
            'success': True,  # 成功标志
            'message': 'AI巡检报告功能开发中',  # 提示消息
            'data': {  # 报告信息
                'title': data['title'],  # 报告标题
                'status': 'pending',  # 状态：待处理
            }
        }), 201  # HTTP状态码201

    except Exception as e:  # 捕获所有异常
        return jsonify({  # 返回错误响应
            'success': False,  # 失败标志
            'message': f'创建报告失败: {str(e)}'  # 错误消息
        }), 500  # HTTP状态码500