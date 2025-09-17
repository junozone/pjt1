from flask import Blueprint, request, jsonify
from backend.config.database import db
from backend.models.member import Member
from backend.utils.error_handlers import handle_api_errors, validate_required_fields

member_bp = Blueprint('members', __name__)

@member_bp.route('', methods=['GET'])
@handle_api_errors
def get_members():
    members = Member.query.all()
    return jsonify({
        'success': True,
        'data': [member.to_dict() for member in members]
    })

@member_bp.route('/<int:member_id>', methods=['GET'])
@handle_api_errors
def get_member(member_id):
    member = Member.query.get_or_404(member_id)
    return jsonify({
        'success': True,
        'data': member.to_dict()
    })

@member_bp.route('', methods=['POST'])
@handle_api_errors
def create_member():
    data = request.get_json()
    if not data:
        raise ValueError("リクエストボディが必要です")

    validate_required_fields(data, ['member_name', 'unit_price'])

    member = Member(
        member_name=data['member_name'],
        job_type=data.get('job_type'),
        unit_price=float(data['unit_price'])
    )

    db.session.add(member)
    db.session.commit()

    return jsonify({
        'success': True,
        'data': member.to_dict()
    }), 201

@member_bp.route('/<int:member_id>', methods=['PUT'])
@handle_api_errors
def update_member(member_id):
    member = Member.query.get_or_404(member_id)
    data = request.get_json()
    if not data:
        raise ValueError("リクエストボディが必要です")

    if 'member_name' in data:
        member.member_name = data['member_name']
    if 'job_type' in data:
        member.job_type = data['job_type']
    if 'unit_price' in data:
        member.unit_price = float(data['unit_price'])

    db.session.commit()

    return jsonify({
        'success': True,
        'data': member.to_dict()
    })

@member_bp.route('/<int:member_id>', methods=['DELETE'])
@handle_api_errors
def delete_member(member_id):
    member = Member.query.get_or_404(member_id)
    db.session.delete(member)
    db.session.commit()

    return jsonify({
        'success': True,
        'message': 'Member deleted successfully'
    })