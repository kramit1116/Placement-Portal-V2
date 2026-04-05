import os
from flask import Flask, jsonify
from flask_cors import CORS
from dotenv import load_dotenv

from routes.admin_routes import admin_bp
from routes.student_routes import student_bp
from routes.company_routes import company_bp

from config import Config 
from extensions import db, jwt
from models import create_admin

def create_app():
    load_dotenv(os.path.join(os.path.dirname(__file__), '.env'))
    app = Flask(__name__)
    app.config.from_object(Config)

    db.init_app(app)
    jwt.init_app(app)

    with app.app_context():
        db.create_all()
        create_admin()

app = create_app()

if __name__ == '__main__':
    app.run(debug=True)