from flask import Blueprint, request, jsonify
from backend.utils.calculation import (
    calculate_project_actual_amounts,
    get_project_summary,
    get_monthly_summary
)

calculation_bp = Blueprint('calculation', __name__)

@calculation_bp.route('/calculate-actuals', methods=['POST'])
def calculate_actuals():
    """案件の実績額を計算・更新"""
    try:
        data = request.get_json() or {}
        project_id = data.get('project_id')
        year_month = data.get('year_month')

        result = calculate_project_actual_amounts(project_id, year_month)

        return jsonify(result), 200 if result['success'] else 500

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@calculation_bp.route('/project-summary/<int:project_id>', methods=['GET'])
def project_summary(project_id):
    """案件の詳細サマリーを取得"""
    try:
        year_month = request.args.get('year_month')
        result = get_project_summary(project_id, year_month)

        return jsonify(result), 200 if result['success'] else 404

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@calculation_bp.route('/monthly-summary/<year_month>', methods=['GET'])
def monthly_summary(year_month):
    """月次の全案件サマリーを取得"""
    try:
        result = get_monthly_summary(year_month)

        return jsonify(result), 200 if result['success'] else 500

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@calculation_bp.route('/dashboard', methods=['GET'])
def dashboard():
    """ダッシュボード用のサマリー情報を取得"""
    try:
        from backend.models.project import Project
        from backend.models.member import Member
        from backend.models.monthly_actual import MonthlyActual
        from sqlalchemy import func
        from backend.config.database import db

        total_projects = Project.query.count()
        total_members = Member.query.count()

        total_budget = db.session.query(func.sum(Project.budget_amount)).scalar() or 0
        total_actual = db.session.query(func.sum(Project.actual_amount)).scalar() or 0

        recent_months = db.session.query(
            MonthlyActual.year_month,
            func.sum(MonthlyActual.actual_amount).label('monthly_total')
        ).group_by(
            MonthlyActual.year_month
        ).order_by(
            MonthlyActual.year_month.desc()
        ).limit(6).all()

        monthly_trends = [
            {
                'year_month': month.year_month,
                'total_amount': float(month.monthly_total or 0)
            }
            for month in reversed(recent_months)
        ]

        return jsonify({
            'success': True,
            'dashboard': {
                'total_projects': total_projects,
                'total_members': total_members,
                'total_budget': float(total_budget),
                'total_actual': float(total_actual),
                'total_variance': float(total_budget) - float(total_actual),
                'monthly_trends': monthly_trends
            }
        })

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500