import os 
from datetime import datetime
from flask import Blueprint, jsonify, request, current_app, Response
from extensions import db, cache
from werkzeug.utils import secure_filename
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

@student_bp.route('/profile', methods=['GET'])
@student_required
def get_profile():
    student = get_student_profile()
    return jsonify(student.to_dict()), 200

@student_bp.route('/profile', methods=['PUT'])
@student_required
def update_profile():
    student = get_student_profile()
    data = request.get_json() or {}

    if 'name' in data:
        student.user.name = data['name'].strip()
    for field in ['branch', 'phone', 'skills','education']:
        if field in data:
            setattr(student, field, str(data[field]).strip())
    
    if 'cgpa' in data:
        try: 
            student.cgpa = float(data['cgpa'])
        except ValueError:
            return jsonify({'message':'CGPA must be a number.'}), 400
    
    if 'year' in data:
        try: 
            student.year = int(data['year'])
        except ValueError:
            return jsonify({'message':'Year must be an integer.'}), 400
    db.session.commit()
    cache.clear()
    return jsonify({'message': 'Profile updated successfully', 'profile': student.to_dict()}), 200

ALLOWED_EXTENSIONS = {'pdf', 'doc', 'docx'}
def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS

@student_bp.route('/profile/resume', methods=['POST'])
@student_required
def upload_resume():
    student = get_student_profile()
    uploaded_file = request.files.get('resume')

    if not uploaded_file or uploaded_file.filename == "":
        return jsonify({'message': 'Please choose a file'}), 400
    
    if not allowed_file(uploaded_file.filename):
        return jsonify({'message': 'Only pdf, doc and docx files are allowed.'}), 400
    
    filename = secure_filename(f"resume_{student.id}_{uploaded_file.filename}")
    filepath = os.path.join(current_app.config['UPLOAD_FOLDER'], filename)
    uploaded_file.save(filepath)
    student.resume_filename = filename
    db.session.commit()

    return jsonify({'message': "Resume uploaded successfully", "filename": filename}), 200

from flask import send_from_directory

@student_bp.route('/resume/<filename>')
def get_resume(filename):
    return send_from_directory(
        current_app.config['UPLOAD_FOLDER'],
        filename
    )

@student_bp.route("/applications", methods=["GET"])
@student_required
def my_applications():
    student = get_student_profile()
    applications = Application.query.filter_by(student_id=student.id).order_by(Application.updated_at.desc()).all()
    return jsonify([item.to_dict() for item in applications]), 200

def build_confirmation_html(record):
    joining_date = record.joining_date.strftime("%d-%m-%Y") if record.joining_date else "To be announced"
    return f"""
    <html>
    <head>
      <title>Placement Confirmation</title>
      <style>
        body {{ font-family: Arial, sans-serif; max-width: 700px; margin: 40px auto; line-height: 1.6; }}
        .card {{ border: 1px solid #ddd; padding: 24px; border-radius: 10px; }}
        h1 {{ color: #0d6efd; }}
      </style>
    </head>
    <body>
      <div class="card">
        <h1>Placement Confirmation</h1>
        <p>This is to confirm that <strong>{record.student.user.name}</strong> has been placed in <strong>{record.drive.company.user.name}</strong>.</p>
        <p><strong>Position:</strong> {record.job_title}</p>
        <p><strong>Salary Package:</strong> {record.salary or "Not specified"}</p>
        <p><strong>Joining Date:</strong> {joining_date}</p>
        <p><strong>Generated On:</strong> {datetime.utcnow().strftime("%d-%m-%Y %H:%M UTC")}</p>
      </div>
    </body>
    </html>
    """

@student_bp.route("/placements/<int:placement_id>/confirmation", methods=['GET'])
@student_required
def placement_confirmation(placement_id):
    student = get_student_profile()
    record = Placement.query.get_or_404(placement_id)
    if record.student_id != student.id:
        return jsonify({'message': "You can't do this for different student id, not allowed"}), 403
    
    html = build_confirmation_html(record)
    headers = {
        "Content-Type": "text/html",
        "Content-Disposition": f"attachment; filename=placement_confirmation_{record.id}.html"
    }
    return Response(html, headers=headers)

@student_bp.route("/placements", methods=['GET'])
@student_required
def my_placements():
    student = get_student_profile()
    placements = Placement.query.filter_by(student_id=student.id).order_by(Placement.id.desc()).all()
    items = []
    for record in placements:
        item = record.to_dict()
        item['confirmation_url'] = f"http://localhost:5000/api/student/placements/{record.id}/confirmation"
        items.append(item)
    return jsonify(items), 200

@student_bp.route("/export/applications", methods=["POST"])
@student_required
def export_applications():
    student = get_student_profile()
    user = get_current_user()
    from tasks import export_student_applications_csv

    try:
        task = export_student_applications_csv.delay(student.id, user.email)
        return jsonify({"message": "Export started", "task_id": task.id, "mode": "async"}), 202
    except Exception:
        filename = export_student_applications_csv(student.id, user.email)
        return jsonify({"message": "Export completed", "filename": filename, "mode": "sync"}), 200


@student_bp.route("/export/<task_id>", methods=["GET"])
@student_required
def export_status(task_id):
    from tasks import export_student_applications_csv

    result = export_student_applications_csv.AsyncResult(task_id)
    if result.state == "PENDING":
        return jsonify({"status": "pending"}), 200
    if result.state == "SUCCESS":
        return jsonify({"status": "done", "filename": result.result}), 200
    if result.state == "FAILURE":
        return jsonify({"status": "failed", "message": "Export failed"}), 200
    return jsonify({"status": result.state.lower()}), 200


@student_bp.route("/export/download/<filename>", methods=["GET"])
@student_required
def download_export(filename):
    student = get_student_profile()
    if not filename.startswith(f"applications_{student.id}_"):
        return jsonify({"message": "Not allowed"}), 403
    return send_from_directory(current_app.config["EXPORT_FOLDER"], filename, as_attachment=True)

#Milestone-PPA-V2 Student-Dashboard-Management