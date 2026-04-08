import os 
from datetime import datetime
from flask import Blueprint, jsonify, request
from extensions import db, cache
from sqlalchemy import or_
from models import  Application, CompanyProfile, Drive, Placement, User
from routes.helpers import student_required, get_current_user, check_drive_eligibility

student_bp = Blueprint('student', __name__)

def get_student_profile():
    user = get_current_user()
    if not user:
        return None 
    return user.student_profile

@student_bp.route('/dashboard', methods=['GET'])
@student_required 
def dashboard():
    student = get_student_profile()
    applications = Application.query.filter_by(student_id=student.id).order_by(Application.updated_at.desc()).all()
    placements = Placement.query.filter_by(student_id=student.id).order_by(Placement.id.desc()).all()

    return jsonify(
        {
            "profile" : student.to_dict(),
            "stats": {
                "applications": len(applications),
                "shortlisted": sum(1 for app in applications if app.status in ['shortlisted', 'interview_scheduled']),
                "selected": sum(1 for app in applications if app.status in ['placed', 'selected']),
                "placements": len(placements)
            },
            "applications" : [app.to_dict() for app in applications],
            "placements" : [item.to_dict() for item in placements]
        }
    ), 200

@student_bp.route('/drives', methods=['GET'])
@student_required
def list_drives():
    student = get_student_profile()
    search = request.args.get('search', '').strip()
    eligible_only = request.args.get('eligible_only', 'false').lower() == 'true'

    cache_key = f"student_{student.id}_{search}_{eligible_only}"
    cached = cache.get(cache_key)
    if cached:
        return jsonify(cached), 200
    
    query = Drive.query.filter_by(status="approved")
    if search:
        query = query.join(Drive.company).filter(
            or_(Drive.job_title.ilike(f'%{search}%'),
                Drive.job_description.ilike(f'%{search}%'),
                Drive.required_skills.ilike(f'%{search}%'),
                CompanyProfile.user.has(User.name.ilike(f'%{search}%'))
            )
        )
    
    drives = query.order_by(Drive.application_deadline.asc()).all()
    applied_ids = {app.drive_id for app in student.applications}

    items = []
    for drive in drives:
        if drive.application_deadline < datetime.utcnow():
            continue
        
        is_eligible, message = check_drive_eligibility(student, drive)
        if eligible_only and not is_eligible:
            continue

        item = drive.to_dict()
        item['already_applied'] = drive.id in applied_ids
        item['eligible'] = is_eligible
        item['eligibility_message'] = message
        items.append(item)
    cache.set(cache_key, items, timeout=90)
    return jsonify(items), 200

@student_bp.route('/drives/<int:drive_id>/apply', methods=['POST'])
@student_required
def apply_drive(drive_id):
    student = get_student_profile()
    drive = Drive.query.get_or_404(drive_id)

    if drive.application_deadline < datetime.utcnow():
        return jsonify({'message':'Application deadline has passed'}), 400
    if drive.status != 'approved':
        return jsonify({'message':'This drive is not open for applications'}), 400
    
    existing = Application.query.filter_by(student_id=student.id, drive_id=drive.id).first()
    if existing:
        return jsonify({'message':'You have already applied for this drive'}), 400
    
    is_eligible, message = check_drive_eligibility(student, drive)
    if not is_eligible:
        return jsonify({"message" : message}), 400
    
    application = Application(student_id=student.id, drive_id=drive.id)
    db.session.add(application)
    db.session.commit()
    cache.clear()
    return jsonify({'message': "Application submitted successfully", "application": application.to_dict()}), 201

     
