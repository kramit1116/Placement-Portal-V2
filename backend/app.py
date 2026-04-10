import os
from flask import Flask, jsonify
from flask_cors import CORS
from dotenv import load_dotenv 

from routes.admin_routes import admin_bp
from routes.student_routes import student_bp
from routes.company_routes import company_bp
from routes.auth_routes import auth_bp 

from config import Config 
from extensions import db, jwt, cache, init_celery, jwt, mail
from models import create_admin

def create_app():
    load_dotenv(os.path.join(os.path.dirname(__file__), '.env'))
    app = Flask(__name__)
    app.config.from_object(Config)

    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    os.makedirs(app.config['EXPORT_FOLDER'], exist_ok=True)

    db.init_app(app)
    jwt.init_app(app)
    mail.init_app(app)
    CORS(app, resources={r"/api/*": {"origins": app.config['CORS_ORIGINS']}})
    
    try:
        import redis
        client = redis.from_url(app.config['REDIS_URL'])
        client.ping()
        client.init_app(app)
    except Exception:
        app.config["CACHE_TYPE"] = "SimpleCache"
        cache.init_app(app)

    with app.app_context():
        db.create_all()
        create_admin()

    init_celery(app)
    
    app.register_blueprint(auth_bp, url_prefix='/api/auth')
    app.register_blueprint(admin_bp, url_prefix='/api/admin')
    app.register_blueprint(student_bp, url_prefix='/api/student')
    app.register_blueprint(company_bp, url_prefix='/api/company')

    @app.route('/')
    def home():
        return jsonify({'message': 'Placement Portal V2 API is running!'}), 200

    return app

app = create_app()

if __name__ == '__main__':
    app.run(debug=True)