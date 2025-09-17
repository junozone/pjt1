from flask import Blueprint, request, jsonify
from sqlalchemy.exc import IntegrityError
from backend.config.database import db
from backend.models.monthly_assignment import MonthlyAssignment
from backend.models.member import Member
from backend.models.project import Project

assignment_bp = Blueprint('assignments', __name__)

@assignment_bp.route('', methods=['GET'])
def get_assignments():
    try:
        year_month = request.args.get('year_month')
        member_id = request.args.get('member_id')
        project_id = request.args.get('project_id')

        query = MonthlyAssignment.query

        if year_month:
            query = query.filter(MonthlyAssignment.year_month == year_month)
        if member_id:
            query = query.filter(MonthlyAssignment.member_id == member_id)
        if project_id:
            query = query.filter(MonthlyAssignment.project_id == project_id)

        assignments = query.all()

        result = []
        for assignment in assignments:
            assignment_dict = assignment.to_dict()

            member = Member.query.get(assignment.member_id)
            project = Project.query.get(assignment.project_id)

            assignment_dict['member_name'] = member.member_name if member else None
            assignment_dict['project_name'] = project.project_name if project else None

            result.append(assignment_dict)

        return jsonify({
            'success': True,
            'data': result
        })

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@assignment_bp.route('/<int:assignment_id>', methods=['GET'])
def get_assignment(assignment_id):
    try:
        assignment = MonthlyAssignment.query.get_or_404(assignment_id)
        assignment_dict = assignment.to_dict()

        member = Member.query.get(assignment.member_id)
        project = Project.query.get(assignment.project_id)

        assignment_dict['member_name'] = member.member_name if member else None
        assignment_dict['project_name'] = project.project_name if project else None

        return jsonify({
            'success': True,
            'data': assignment_dict
        })

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 404

@assignment_bp.route('', methods=['POST'])
def create_assignment():
    try:
        data = request.get_json()

        assignment = MonthlyAssignment(
            member_id=data['member_id'],
            project_id=data['project_id'],
            year_month=data['year_month'],
            assignment_ratio=data.get('assignment_ratio', 0)
        )

        db.session.add(assignment)
        db.session.commit()

        return jsonify({
            'success': True,
            'data': assignment.to_dict()
        }), 201

    except IntegrityError:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': 'Assignment for this member, project, and month already exists'
        }), 400
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 400

@assignment_bp.route('/<int:assignment_id>', methods=['PUT'])
def update_assignment(assignment_id):
    try:
        assignment = MonthlyAssignment.query.get_or_404(assignment_id)
        data = request.get_json()

        assignment.assignment_ratio = data.get('assignment_ratio', assignment.assignment_ratio)

        db.session.commit()

        return jsonify({
            'success': True,
            'data': assignment.to_dict()
        })

    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 400

@assignment_bp.route('/<int:assignment_id>', methods=['DELETE'])
def delete_assignment(assignment_id):
    try:
        assignment = MonthlyAssignment.query.get_or_404(assignment_id)
        db.session.delete(assignment)
        db.session.commit()

        return jsonify({
            'success': True,
            'message': 'Assignment deleted successfully'
        })

    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 400

@assignment_bp.route('/bulk', methods=['POST'])
def bulk_create_assignments():
    try:
        data = request.get_json()
        assignments_data = data.get('assignments', [])

        assignments = []
        for assignment_data in assignments_data:
            assignment = MonthlyAssignment(
                member_id=assignment_data['member_id'],
                project_id=assignment_data['project_id'],
                year_month=assignment_data['year_month'],
                assignment_ratio=assignment_data.get('assignment_ratio', 0)
            )
            assignments.append(assignment)

        db.session.add_all(assignments)
        db.session.commit()

        return jsonify({
            'success': True,
            'data': [assignment.to_dict() for assignment in assignments],
            'message': f'{len(assignments)} assignments created successfully'
        }), 201

    except IntegrityError:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': 'One or more assignments already exist for the given member, project, and month'
        }), 400
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 400