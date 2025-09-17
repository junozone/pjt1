from flask import Flask
from flask_cors import CORS
from dotenv import load_dotenv
import os

def create_app():
    load_dotenv()

    app = Flask(__name__,
                static_folder='../../frontend/static',
                template_folder='../../frontend/templates')

    app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'dev-secret-key')

    CORS(app)

    from backend.config.database import init_db
    init_db(app)

    from backend.routes import register_routes
    register_routes(app)

    return app