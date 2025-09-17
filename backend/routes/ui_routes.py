from flask import Blueprint, render_template

ui_bp = Blueprint('ui', __name__)

@ui_bp.route('/')
def index():
    """メインダッシュボード"""
    return render_template('index.html')

@ui_bp.route('/projects')
def projects():
    """案件一覧画面"""
    return render_template('projects.html')

@ui_bp.route('/members')
def members():
    """担当者一覧画面"""
    return render_template('members.html')

@ui_bp.route('/assignments')
def assignments():
    """月次アサイン管理画面"""
    return render_template('assignments.html')

@ui_bp.route('/actuals')
def actuals():
    """実績工数入力画面"""
    return render_template('actuals.html')

@ui_bp.route('/reports')
def reports():
    """レポート画面"""
    return render_template('reports.html')