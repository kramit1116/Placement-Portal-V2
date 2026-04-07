from flask import Blueprint, jsonify, request 
from extensions import db, cache
from sqlalchemy import or_
from routes.helpers import admin_required 
from models import Application, CompanyProfile, StudentProfile, User, Drive

admin_bp = Blueprint('admin', __name__)

@admin_bp.route('/dashboard', methods=['GET'])
@admin_required 
def dashboard():
    cached = cache.get('admin_dashboard')
    if cached: 
        return jsonify(cached), 200
    
    data = {
        "total_students" : StudentProfile.query.count(),
        "total_companies" : CompanyProfile.query.count(),
        "total_drives" : Drive.query.count(),
        "total_applications" : Application.query.count(),
        "pending_companies" : CompanyProfile.query.filter_by(approval_status='pending').count(),
        "pending_drives" : Drive.query.filter_by(status='pending').count(),
    }
    cache.set('admin_dashboard', data, timeout=120)
    return jsonify(data), 200

@admin_bp.route('/companies', methods=['GET'])
@admin_required 
def list_companies():
    search = request.args.get('search', '').strip()
    status = request.args.get('status', '').strip()

    query = CompanyProfile.query 
    if search: 
        query = query.filter(or_(User.name.ilike(f'%{search}%'),
                                 CompanyProfile.industry.ilike(f'%{search}%'),
                                 CompanyProfile.location.ilike(f'%{search}%')))
    if status:
        query = query.filter_by(approval_status=status)

    companies = query.order_by(CompanyProfile.id.desc()).all()
    return jsonify([item.to_dict() for item in companies]), 200

@admin_bp.route('/companies/<int:company_id>/action', methods=['POST'])
@admin_required 
def company_action(company_id):
    company = CompanyProfile.query.get_or_404(company_id)
    data = request.get_json() or {}
    action = data.get("action", "")
    user = User.query.get(company.user_id)

    if action == "approve":
        company.approval_status = "approved"
    elif action == "reject":
        company.approval_status = "rejected"
    elif action == 'blacklist' and user:
        user.is_active = False
        if user.role == 'company' and user.company_profile:
            for drive in user.company_profile.drives:
                drive.approval_status = 'cancelled'
    elif action == "unblacklist" and user :
        user.is_active = True
        if user.role == 'company' and user.company_profile:
            for drive in user.company_profile.drives:
                if drive.approval_status == 'cancelled':
                    drive.approval_status = 'approved'
    else: 
        return jsonify({'message':'Invalid action'}), 400
    db.session.commit()
    cache.clear()
    return jsonify({'message':'Company updated successfully'}), 200