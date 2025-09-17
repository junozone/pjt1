from backend.config.database import db
from backend.models.project import Project
from backend.models.monthly_actual import MonthlyActual
from sqlalchemy import func

def calculate_project_actual_amounts(project_id=None, year_month=None):
    """
    案件の実績額を計算・更新する

    Args:
        project_id: 特定の案件IDを指定（Noneの場合は全案件）
        year_month: 特定の年月を指定（Noneの場合は全期間）

    Returns:
        dict: 計算結果
    """
    try:
        if project_id:
            projects = Project.query.filter(Project.project_id == project_id).all()
        else:
            projects = Project.query.all()

        updated_projects = []

        for project in projects:
            query = MonthlyActual.query.filter(MonthlyActual.project_id == project.project_id)

            if year_month:
                query = query.filter(MonthlyActual.year_month == year_month)

            total_actual_amount = query.with_entities(
                func.sum(MonthlyActual.actual_amount)
            ).scalar() or 0

            project.actual_amount = total_actual_amount
            updated_projects.append({
                'project_id': project.project_id,
                'project_name': project.project_name,
                'actual_amount': float(total_actual_amount)
            })

        db.session.commit()

        return {
            'success': True,
            'updated_projects': updated_projects,
            'message': f'{len(updated_projects)} projects updated'
        }

    except Exception as e:
        db.session.rollback()
        return {
            'success': False,
            'error': str(e)
        }

def get_project_summary(project_id, year_month=None):
    """
    案件の詳細な実績サマリーを取得する

    Args:
        project_id: 案件ID
        year_month: 年月（Noneの場合は全期間）

    Returns:
        dict: サマリー情報
    """
    try:
        project = Project.query.get(project_id)
        if not project:
            return {
                'success': False,
                'error': 'Project not found'
            }

        query = db.session.query(
            MonthlyActual.year_month,
            func.sum(MonthlyActual.actual_hours).label('total_hours'),
            func.sum(MonthlyActual.actual_amount).label('total_amount'),
            func.count(MonthlyActual.member_id.distinct()).label('member_count')
        ).filter(MonthlyActual.project_id == project_id)

        if year_month:
            query = query.filter(MonthlyActual.year_month == year_month)
            monthly_summary = query.first()

            return {
                'success': True,
                'project': project.to_dict(),
                'summary': {
                    'year_month': year_month,
                    'total_hours': float(monthly_summary.total_hours or 0),
                    'total_amount': float(monthly_summary.total_amount or 0),
                    'member_count': monthly_summary.member_count or 0
                } if monthly_summary else {
                    'year_month': year_month,
                    'total_hours': 0,
                    'total_amount': 0,
                    'member_count': 0
                }
            }
        else:
            monthly_summaries = query.group_by(MonthlyActual.year_month).order_by(MonthlyActual.year_month).all()

            total_hours = sum(float(summary.total_hours or 0) for summary in monthly_summaries)
            total_amount = sum(float(summary.total_amount or 0) for summary in monthly_summaries)

            return {
                'success': True,
                'project': project.to_dict(),
                'summary': {
                    'total_hours': total_hours,
                    'total_amount': total_amount,
                    'monthly_details': [
                        {
                            'year_month': summary.year_month,
                            'total_hours': float(summary.total_hours or 0),
                            'total_amount': float(summary.total_amount or 0),
                            'member_count': summary.member_count or 0
                        }
                        for summary in monthly_summaries
                    ]
                }
            }

    except Exception as e:
        return {
            'success': False,
            'error': str(e)
        }

def get_monthly_summary(year_month):
    """
    月次の全案件サマリーを取得する

    Args:
        year_month: 年月

    Returns:
        dict: 月次サマリー情報
    """
    try:
        query = db.session.query(
            Project.project_id,
            Project.project_name,
            Project.budget_amount,
            func.sum(MonthlyActual.actual_hours).label('total_hours'),
            func.sum(MonthlyActual.actual_amount).label('total_amount'),
            func.count(MonthlyActual.member_id.distinct()).label('member_count')
        ).outerjoin(
            MonthlyActual,
            (Project.project_id == MonthlyActual.project_id) &
            (MonthlyActual.year_month == year_month)
        ).group_by(
            Project.project_id,
            Project.project_name,
            Project.budget_amount
        ).all()

        projects_summary = []
        total_budget = 0
        total_actual = 0

        for row in query:
            project_data = {
                'project_id': row.project_id,
                'project_name': row.project_name,
                'budget_amount': float(row.budget_amount or 0),
                'total_hours': float(row.total_hours or 0),
                'total_amount': float(row.total_amount or 0),
                'member_count': row.member_count or 0,
                'variance': float(row.budget_amount or 0) - float(row.total_amount or 0)
            }
            projects_summary.append(project_data)
            total_budget += float(row.budget_amount or 0)
            total_actual += float(row.total_amount or 0)

        return {
            'success': True,
            'year_month': year_month,
            'summary': {
                'total_budget': total_budget,
                'total_actual': total_actual,
                'total_variance': total_budget - total_actual,
                'project_count': len(projects_summary)
            },
            'projects': projects_summary
        }

    except Exception as e:
        return {
            'success': False,
            'error': str(e)
        }