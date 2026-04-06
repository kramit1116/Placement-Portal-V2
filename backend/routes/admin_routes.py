from flask import Blueprint, jsonify, request 
from extensions import db 
from routes.helpers import admin_required 
from models import Application, CompanyProfile, StudentProfile, User, Drive

admin_bp = Blueprint('admin', __name__)