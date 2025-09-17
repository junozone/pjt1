from flask import Blueprint, request, jsonify
from backend.config.database import db
from backend.models.project import Project
from backend.utils.error_handlers import handle_api_errors, validate_required_fields, validate_date_format

project_bp = Blueprint('projects', __name__)

@project_bp.route('', methods=['GET'])
@handle_api_errors
def get_projects():
    projects = Project.query.all()
    return jsonify({
        'success': True,
        'data': [project.to_dict() for project in projects]
    })

@project_bp.route('/<int:project_id>', methods=['GET'])
@handle_api_errors
def get_project(project_id):
    project = Project.query.get_or_404(project_id)
    return jsonify({
        'success': True,
        'data': project.to_dict()
    })

@project_bp.route('', methods=['POST'])
@handle_api_errors
def create_project():
    data = request.get_json()
    if not data:
        raise ValueError("リクエストボディが必要です")

    validate_required_fields(data, ['project_name', 'start_date', 'budget_amount'])

    project = Project(
        project_name=data['project_name'],
        start_date=validate_date_format(data['start_date']),
        end_date=validate_date_format(data['end_date']) if data.get('end_date') else None,
        budget_amount=float(data['budget_amount']),
        progress_rate=float(data.get('progress_rate', 0)),
        responsible_person=data.get('responsible_person'),
        related_persons=data.get('related_persons'),
        accounting_type=data.get('accounting_type', 'expense'),
        cost_category=data.get('cost_category', 'cost')
    )

    db.session.add(project)
    db.session.commit()

    return jsonify({
        'success': True,
        'data': project.to_dict()
    }), 201

@project_bp.route('/<int:project_id>', methods=['PUT'])
@handle_api_errors
def update_project(project_id):
    project = Project.query.get_or_404(project_id)
    data = request.get_json()
    if not data:
        raise ValueError("リクエストボディが必要です")

    if 'project_name' in data:
        project.project_name = data['project_name']
    if 'start_date' in data:
        project.start_date = validate_date_format(data['start_date'])
    if 'end_date' in data:
        project.end_date = validate_date_format(data['end_date'])
    if 'budget_amount' in data:
        project.budget_amount = float(data['budget_amount'])
    if 'progress_rate' in data:
        project.progress_rate = float(data['progress_rate'])
    if 'responsible_person' in data:
        project.responsible_person = data['responsible_person']
    if 'related_persons' in data:
        project.related_persons = data['related_persons']
    if 'accounting_type' in data:
        project.accounting_type = data['accounting_type']
    if 'cost_category' in data:
        project.cost_category = data['cost_category']

    db.session.commit()

    return jsonify({
        'success': True,
        'data': project.to_dict()
    })

@project_bp.route('/<int:project_id>', methods=['DELETE'])
@handle_api_errors
def delete_project(project_id):
    project = Project.query.get_or_404(project_id)
    db.session.delete(project)
    db.session.commit()

    return jsonify({
        'success': True,
        'message': 'Project deleted successfully'
    })