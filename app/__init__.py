from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_bcrypt import Bcrypt
from flask_jwt_extended import JWTManager
from flask_cors import CORS
from flasgger import Swagger
from dotenv import load_dotenv
from urllib.parse import quote_plus
import os

# Load environment variables
load_dotenv()

# Initialize extensions
db = SQLAlchemy()
bcrypt = Bcrypt()
jwt = JWTManager()

def create_app():
    """Application factory function"""
    app = Flask(__name__)
    
    # Configuration
    app.config['SECRET_KEY'] = os.getenv('JWT_SECRET_KEY', 'dev-secret-key')
    app.config['JWT_SECRET_KEY'] = os.getenv('JWT_SECRET_KEY', 'dev-secret-key')
    
    # MySQL Database Configuration
    db_user = os.getenv('DB_USER', 'root')
    db_password = quote_plus(os.getenv('DB_PASSWORD', ''))
    db_host = os.getenv('DB_HOST', 'localhost')
    db_port = os.getenv('DB_PORT', '3306')
    db_name = os.getenv('DB_NAME', 'user_management')
    
    app.config['SQLALCHEMY_DATABASE_URI'] = f'mysql+pymysql://{db_user}:{db_password}@{db_host}:{db_port}/{db_name}'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    
    # Initialize extensions with app
    db.init_app(app)
    bcrypt.init_app(app)
    jwt.init_app(app)
    CORS(app)
    
    # Initialize Swagger
    from app.swagger_config import swagger_config, swagger_template
    Swagger(app, config=swagger_config, template=swagger_template)
    
    # Register API v1 routes
    from app.routes import api
    from app.task_routes import task_api
    from app.admin_routes import admin_api
    
    app.register_blueprint(api, url_prefix='/api/v1')
    app.register_blueprint(task_api, url_prefix='/api/v1')
    app.register_blueprint(admin_api, url_prefix='/api/v1/admin')
    
    # Create database tables
    with app.app_context():
        db.create_all()
    
    return app
