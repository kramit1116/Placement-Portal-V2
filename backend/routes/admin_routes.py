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
                drive.status = 'cancelled'
    elif action == "unblacklist" and user :
        user.is_active = True
        if user.role == 'company' and user.company_profile:
            for drive in user.company_profile.drives:
                if drive.status == 'cancelled':
                    drive.status = 'approved'
    else: 
        return jsonify({'message':'Invalid action'}), 400
    db.session.commit()
    cache.clear()
    return jsonify({'message':'Company updated successfully'}), 200

@admin_bp.route('/drives', methods=['GET'])
@admin_required
def list_drives():
    search = request.args.get('search', '').strip()
    status = request.args.get('status', '').strip()

    query = Drive.query
    if search: 
        query = query.filter(
            or_(
                Drive.job_title.ilike(f'%{search}%'),
                Drive.job_description.ilike(f'%{search}%'),
            )
        )
    if status:
        query = query.filter_by(status=status)

    drives = query.order_by(Drive.id.desc()).all()
    return jsonify([item.to_dict() for item in drives]), 200

@admin_bp.route('/drives/<int:drive_id>/action', methods=['POST'])
@admin_required
def drive_action(drive_id):
    drive = Drive.query.get_or_404(drive_id)
    data = request.get_json() or {}
    action = data.get("action", "")

    if action == "approve":
        drive.status = "approved"
    elif action == "reject":
        drive.status = "rejected"
    elif action == "close":
        drive.status = "closed"
    else:
        return jsonify({"message": "Invalid action for the drive"}), 400
    
    db.session.commit()
    cache.clear()
    return jsonify({"message": "Drive updated successfully"}), 200

@admin_bp.route('/students', methods=['GET'])
@admin_required
def list_students():
    search = request.args.get('search','').strip()

    query = StudentProfile.query 
    if search:
        query = query.filter(
            or_(
                User.name.ilike(f'%{search}%'),
                StudentProfile.branch.ilike(f'%{search}%'),
                StudentProfile.roll_no.ilike(f'%{search}%')
            )
        )
    
    students = query.order_by(StudentProfile.id.desc()).all()
    return jsonify([item.to_dict() for item in students]), 200

@admin_bp.route('/students/<int:student_id>/action', methods=['POST'])
@admin_required
def student_action(student_id):
     student = StudentProfile.query.get_or_404(student_id)
     data = request.get_json() or {}
     action = data.get("action", "")
     user = User.query.get(student.user_id)

     if action == "blacklist" and user:
        user.is_active = False
     elif action == "unblacklist" and user:
        user.is_active = True
     else:
        return jsonify({'message':'Invalid action'}), 400
     db.session.commit()
     return jsonify({'message':'Student updated successfully'}), 200

@admin_bp.route('/applications', methods=['GET'])
@admin_required
def list_applications():
    applications = Application.query.order_by(Application.updated_at.desc()).all()
    return jsonify([{
        **app.to_dict(),
        "resume_filename": app.student.resume_filename
    } for app in applications]), 200

@admin_bp.route('/reports/monthly/send', methods=['POST'])
@admin_required
def send_report_now():
    from tasks import send_monthly_report 

    task = send_monthly_report.delay()
    return jsonify({"message":"Monthly report job started", "task_id":task.id}), 202
#Milestone-PPA-V2 Admin-Dashboard-Management