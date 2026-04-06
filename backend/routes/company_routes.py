from flask import Blueprint, jsonify, request
from extensions import db
from models import Application, Drive, Placement
from routes.helpers import company_required

company_bp = Blueprint('company', __name__)