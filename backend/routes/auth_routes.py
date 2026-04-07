from datetime import timedelta

from flask import Blueprint, jsonify, request 
from flask_jwt_extended import create_access_token, jwt_required

from extensions import db 
from routes.helpers import get_current_user
from models import CompanyProfile, StudentProfile, User

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/register/student', methods=['POST'])
def register_student():
    data = request.get_json() or {}
    required_fields = ['name', 'email', 'password', 'roll_no', 'branch', 'cgpa', 'year']

    for field in required_fields:
        if not data.get(field):
            return jsonify({'message':f"{field} is required"}), 400
        
    email = data["email"].strip().lower()
    roll_no = data["roll_no"].strip().upper()

    if User.query.filter_by(email=email).first():
        return jsonify({'message':'Email ID already exists.'}), 400
    
    if StudentProfile.query.filter_by(roll_no=roll_no).first():
        return jsonify({'message':'Roll number already exists.'}), 400
    
    try: 
        cgpa = float(data['cgpa'])
        year = int(data['year'])
    except ValueError:
        return jsonify({'message':'CGPA must be a number and Year must be an integer.'}), 400
    
    if cgpa < 0.0 or cgpa > 10.0:
        return jsonify({'message':'CGPA must be between 0 and 10'}), 400
    
    user = User(email=email, role='student', name=data['name'].strip())
    user.set_password(data['password'])
    db.session.add(user)
    db.session.flush()

    profile = StudentProfile(
        user_id=user.id,
        roll_no=roll_no,
        branch=data['branch'].strip(),
        cgpa=cgpa,
        year=year,
        phone = data.get('phone', '').strip(),
        skills = data.get('skills', '').strip(),
        education = data.get('education', '').strip()
    )
    db.session.add(profile)
    db.session.commit()

    return jsonify({'message':'Student registered successfully'}), 201

@auth_bp.route('/register/company', methods=['POST'])
def register_company():
    data = request.get_json() or {}
    required_fields = ['name', 'email', 'password']

    for field in required_fields:
        if not data.get(field):
            return jsonify({'message':f"{field} is required"}), 400
        
    email = data["email"].strip().lower()

    if User.query.filter_by(email=email).first():
        return jsonify({'message':'Email ID already exists.'}), 400
    
    user = User(email=email, role='company', name=data['name'].strip())
    user.set_password(data['password'])
    db.session.add(user)
    db.session.flush()

    profile = CompanyProfile(
        user_id=user.id,
        industry=data.get('industry', '').strip(),
        location=data.get('location', '').strip(),
        hr_contact=data.get('hr_contact', '').strip(),
        website=data.get('website', '').strip(),
        description=data.get('description', '').strip()
    )
    db.session.add(profile)
    db.session.commit()

    return jsonify({'message':'Company registered successfully. Wait for admin approval.'}), 201

@auth_bp.route('/login', methods=['POST'])
def login():
    data = request.get_json() or {}
    email = data.get('email', '').strip().lower()
    password = data.get('password', '')

    if not email or not password:
        return jsonify({'message':'Email and password are required'}), 400
    
    user = User.query.filter_by(email=email).first()
    if not user or not user.check_password(password):
        return jsonify({'message':'Invalid email or password'}), 401
    if not user.is_active:
        return jsonify({'message':'Your account has been blacklisted'}), 403
    if user.role == 'company':
        if not user.company_profile:
            return jsonify({'message':'Company profile not found. Contact support.'}), 404
        elif user.company_profile.approval_status == 'pending':
            return jsonify({'message':'Your company profile is pending approval by admin'}), 403
        elif user.company_profile.approval_status == 'rejected':
            return jsonify({'message':'Your company profile has been rejected. Contact support.'}), 403
    
    access_token = create_access_token(identity=str(user.id), additional_claims={'role': user.role}, expires_delta=timedelta(days=1))
    profile = None 
    if user.role == 'student' and user.student_profile:
        profile = user.student_profile.to_dict()
    elif user.role == 'company' and user.company_profile:
        profile = user.company_profile.to_dict()

    return jsonify({'token': access_token, 'user': user.to_dict(), 'profile': profile}), 200

@auth_bp.route('/me', methods=['GET'])
@jwt_required()
def me():
    user = get_current_user()
    if not user:
         return jsonify({'message':'User not found'}), 404
    profile = None
    if user.role == 'student' and user.student_profile:
        profile = user.student_profile.to_dict()
    elif user.role == 'company' and user.company_profile:
        profile = user.company_profile.to_dict()
    
    return jsonify({'user': user.to_dict(), 'profile': profile}), 200

