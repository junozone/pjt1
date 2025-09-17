from .project_routes import project_bp
from .member_routes import member_bp
from .assignment_routes import assignment_bp
from .actual_routes import actual_bp
from .calculation_routes import calculation_bp
from .ui_routes import ui_bp

def register_routes(app):
    app.register_blueprint(project_bp, url_prefix='/api/projects')
    app.register_blueprint(member_bp, url_prefix='/api/members')
    app.register_blueprint(assignment_bp, url_prefix='/api/assignments')
    app.register_blueprint(actual_bp, url_prefix='/api/actuals')
    app.register_blueprint(calculation_bp, url_prefix='/api/calculation')
    app.register_blueprint(ui_bp)