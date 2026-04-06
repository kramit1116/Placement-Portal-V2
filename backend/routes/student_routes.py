import os 
from flask import Blueprint, jsonify, request
from extensions import db
from models import  Application, CompanyProfile, Drive, Placement
from routes.helpers import student_required

student_bp = Blueprint('student', __name__)
