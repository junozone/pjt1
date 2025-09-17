from flask import Blueprint, request, jsonify
from sqlalchemy.exc import IntegrityError
from backend.config.database import db
from backend.models.monthly_actual import MonthlyActual
from backend.models.member import Member
from backend.models.project import Project

actual_bp = Blueprint('actuals', __name__)

@actual_bp.route('', methods=['GET'])
def get_actuals():
    try:
        year_month = request.args.get('year_month')
        member_id = request.args.get('member_id')
        project_id = request.args.get('project_id')

        query = MonthlyActual.query

        if year_month:
            query = query.filter(MonthlyActual.year_month == year_month)
        if member_id:
            query = query.filter(MonthlyActual.member_id == member_id)
        if project_id:
            query = query.filter(MonthlyActual.project_id == project_id)

        actuals = query.all()

        result = []
        for actual in actuals:
            actual_dict = actual.to_dict()

            member = Member.query.get(actual.member_id)
            project = Project.query.get(actual.project_id)

            actual_dict['member_name'] = member.member_name if member else None
            actual_dict['project_name'] = project.project_name if project else None

            result.append(actual_dict)

        return jsonify({
            'success': True,
            'data': result
        })

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@actual_bp.route('/<int:actual_id>', methods=['GET'])
def get_actual(actual_id):
    try:
        actual = MonthlyActual.query.get_or_404(actual_id)
        actual_dict = actual.to_dict()

        member = Member.query.get(actual.member_id)
        project = Project.query.get(actual.project_id)

        actual_dict['member_name'] = member.member_name if member else None
        actual_dict['project_name'] = project.project_name if project else None

        return jsonify({
            'success': True,
            'data': actual_dict
        })

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 404

@actual_bp.route('', methods=['POST'])
def create_actual():
    try:
        data = request.get_json()

        member = Member.query.get(data['member_id'])
        if not member:
            return jsonify({
                'success': False,
                'error': 'Member not found'
            }), 404

        actual_hours = float(data.get('actual_hours', 0))
        actual_amount = actual_hours * float(member.unit_price)

        actual = MonthlyActual(
            member_id=data['member_id'],
            project_id=data['project_id'],
            year_month=data['year_month'],
            actual_hours=actual_hours,
            actual_amount=actual_amount
        )

        db.session.add(actual)
        db.session.commit()

        return jsonify({
            'success': True,
            'data': actual.to_dict()
        }), 201

    except IntegrityError:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': 'Actual for this member, project, and month already exists'
        }), 400
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 400

@actual_bp.route('/<int:actual_id>', methods=['PUT'])
def update_actual(actual_id):
    try:
        actual = MonthlyActual.query.get_or_404(actual_id)
        data = request.get_json()

        member = Member.query.get(actual.member_id)
        if not member:
            return jsonify({
                'success': False,
                'error': 'Member not found'
            }), 404

        actual_hours = float(data.get('actual_hours', actual.actual_hours))
        actual.actual_hours = actual_hours
        actual.actual_amount = actual_hours * float(member.unit_price)

        db.session.commit()

        return jsonify({
            'success': True,
            'data': actual.to_dict()
        })

    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 400

@actual_bp.route('/<int:actual_id>', methods=['DELETE'])
def delete_actual(actual_id):
    try:
        actual = MonthlyActual.query.get_or_404(actual_id)
        db.session.delete(actual)
        db.session.commit()

        return jsonify({
            'success': True,
            'message': 'Actual deleted successfully'
        })

    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 400

@actual_bp.route('/bulk', methods=['POST'])
def bulk_create_actuals():
    try:
        data = request.get_json()
        actuals_data = data.get('actuals', [])

        actuals = []
        for actual_data in actuals_data:
            member = Member.query.get(actual_data['member_id'])
            if not member:
                continue

            actual_hours = float(actual_data.get('actual_hours', 0))
            actual_amount = actual_hours * float(member.unit_price)

            actual = MonthlyActual(
                member_id=actual_data['member_id'],
                project_id=actual_data['project_id'],
                year_month=actual_data['year_month'],
                actual_hours=actual_hours,
                actual_amount=actual_amount
            )
            actuals.append(actual)

        db.session.add_all(actuals)
        db.session.commit()

        return jsonify({
            'success': True,
            'data': [actual.to_dict() for actual in actuals],
            'message': f'{len(actuals)} actuals created successfully'
        }), 201

    except IntegrityError:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': 'One or more actuals already exist for the given member, project, and month'
        }), 400
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 400