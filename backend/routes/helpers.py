from datetime import datetime, timezone 
from functools import wraps
from flask import  jsonify
from flask_jwt_extended import get_jwt_identity, verify_jwt_in_request, get_jwt
from models import User 

def get_current_user():
    user_id = get_jwt_identity()
    if not user_id:
        return None
    return User.query.get(int(user_id))

def role_required(required_role):
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            verify_jwt_in_request()
            claims = get_jwt()
            if claims.get('role') != required_role:
                return jsonify({'message': 'Access forbidden: insufficient permissions'}), 403
            
            user = get_current_user()
            if not user:
                return jsonify({'message': 'User not found'}), 404
            if not user.is_active:
                return jsonify({'message': 'User account has been blacklisted'}), 403
            if required_role == 'company':
                if not user.company_profile:
                    return jsonify({'message': 'Company profile not found'}), 404
                elif user.company_profile.approval_status != 'approved':
                    return jsonify({'message': 'Company profile is pending approval'}), 403
            return func(*args, **kwargs)
        return wrapper
    return decorator

def admin_required(func):
    return role_required('admin')(func)

def student_required(func):
    return role_required('student')(func)

def company_required(func):
    return role_required('company')(func)

def utc_now():
    return datetime.now(timezone.utc).replace(tzinfo=None)

def make_naive_utc(value):
    if value is None:
        return None
    if value.tzinfo is not None:
        return value.astimezone(timezone.utc).replace(tzinfo=None)
    return value

def parse_iso_datetime(value):
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    return make_naive_utc(parsed)

def check_drive_eligibility(student, drive):
    if drive.min_cgpa and student.cgpa < drive.min_cgpa:
        return False, f"Minimum CGPA requirement not met (required: {drive.min_cgPA}, your CGPA: {student.cgpa})"
    
    if drive.eligible_year and drive.eligible_year != 0 and student.year < drive.eligible_year:
        return False, f"Eligible year requirement not met (required: {drive.eligible_year}, your year: {student.year})"
    
    if drive.eligible_branches and drive.eligible_branches.lower() != 'all':
        allowed = [item.strip().lower() for item in drive.eligible_branches.split(',') if item.strip()]
        if student.branch.lower() not in allowed:
            return False, f"Eligible branch requirement not met (allowed: {', '.join(allowed)}, your branch: {student.branch})"
        
    return True, "Eligible to apply"