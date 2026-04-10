from flask import Blueprint, jsonify, request
from extensions import db, cache
from models import Application, Drive, Placement
from routes.helpers import company_required, get_current_user, parse_iso_datetime, utc_now

company_bp = Blueprint('company', __name__)

def get_company_profile():
    user = get_current_user()
    if not user:
        return None
    return user.company_profile

@company_bp.route('/dashboard', methods=['GET'])
@company_required
def dashboard():
    company = get_company_profile()
    drives = Drive.query.filter_by(company_id=company.id).order_by(Drive.id.desc()).all()
    total_applications = Application.query.join(Drive).filter(Drive.company_id == company.id).count()
    total_shortlisted = (
        Application.query.join(Drive)
        .filter(Drive.company_id == company.id, Application.status.in_(['shortlisted', 'interview_scheduled']))
        .count()
    )
    total_placed = (
        Application.query.join(Drive)
        .filter(Drive.company_id == company.id, Application.status == 'placed')
        .count()
    )

    return jsonify({
        'company' : company.to_dict(),
        "stats": {
            "total_drives": len(drives),
            "total_applications": total_applications,
            "total_shortlisted": total_shortlisted,
            "total_placed": total_placed
        },
        "drives" : [drive.to_dict() for drive in drives]
    }), 200

@company_bp.route('/drives', methods=['GET'])
@company_required
def list_drives():
    company = get_company_profile()
    drives = Drive.query.filter_by(company_id=company.id).order_by(Drive.id.desc()).all()
    return jsonify([drive.to_dict() for drive in drives]), 200

@company_bp.route('/drives', methods=["POST"])
@company_required
def create_drive():
    company = get_company_profile()
    data = request.get_json() or {}
    required_fields = ['job_title', 'job_description', 'application_deadline']

    for field in required_fields:
        if not data.get(field):
            return jsonify({'message': f"{field} is required"}), 400
        
    try: 
        deadline = parse_iso_datetime(data['application_deadline'])
    except ValueError: 
        return jsonify({'message': "Application deadline must be in ISO format"}), 400    
    if deadline <= utc_now():
        return jsonify({'message': "Application deadline must be in the future"}), 400
    
    try: 
        min_cgpa = float(data.get('min_cgpa', 0.0))
        eligible_year = int(data.get('eligible_year', 0))
    except ValueError:
        return jsonify({'message': 'Minimum CGPA must be a number and Eligible Year must be an integer.'}), 400
    
    drive = Drive(
        company_id=company.id,
        job_title=data['job_title'].strip(),
        job_description=data['job_description'].strip(),
        required_skills=data.get('required_skills', '').strip(),
        min_cgpa=min_cgpa,
        eligible_year=eligible_year,
        eligible_branches=data.get('eligible_branches', 'all').strip(),
        salary=data.get('salary', '').strip(),
        application_deadline=deadline,
        status='pending')
    db.session.add(drive)
    db.session.commit()
    cache.clear()
    return jsonify({'message': 'Drive created successfully', 'drive': drive.to_dict()}), 201

@company_bp.route('/profile', methods=['GET'])
@company_required
def get_profile():
    company = get_company_profile()
    return jsonify(company.to_dict()), 200

@company_bp.route('/profile', methods=['PUT'])
@company_required
def update_profile():
    company = get_company_profile()
    data = request.get_json() or {}
    if 'name' in data:
        company.user.name = str(data['name']).strip()

    for field in [ 'industry', 'location', 'hr_contact', 'website', 'description']:
        if field in data: 
            setattr(company, field, str(data.get(field, '')).strip())
    db.session.commit()
    cache.clear()
    return jsonify({'message': "Profile updated successfully", "company": company.to_dict()}), 200

@company_bp.route('/drives/<int:drive_id>/applications', methods=['GET'])
@company_required
def drive_applications(drive_id):
    company = get_company_profile()
    drive = Drive.query.get_or_404(drive_id)
    if drive.company_id != company.id:
        return jsonify({'message': 'You do not have permission to view applications for this drive'}), 403
    applications = Application.query.filter_by(drive_id=drive.id).order_by(Application.updated_at.desc()).all()
    return jsonify({"drive":drive.to_dict(), "applications": [
        {
            **app.to_dict(),
            "resume_filename": app.student.resume_filename 
        }
        for app in applications
    ]}), 200

@company_bp.route('/applications/<int:application_id>', methods=['PUT'])
@company_required
def update_application(application_id):
    company = get_company_profile()
    application = Application.query.get_or_404(application_id)
    drive = Drive.query.get(application.drive_id)

    if not drive or drive.company_id != company.id:
        return jsonify({'message': 'You do not have permission to update this application'}), 403
    
    data = request.get_json() or {}
    valid_statuses = ['applied','shortlisted','interview_scheduled','rejected','placed', 'selected']

    if "status" in data:
        if data['status'] not in valid_statuses:
            return jsonify({'message': f"Invalid status. Valid statuses are: {', '.join(valid_statuses)}"}), 400
        application.status = data['status']
    
    if data.get("interview_datetime"):
        try: 
            application.interview_datetime = parse_iso_datetime(data['interview_datetime'])
        except ValueError:
            return jsonify({'message': "Interview datetime must be in ISO format"}), 400
    
    if "feedback" in data:
        application.feedback = str(data.get("feedback","")).strip()

    if application.status == 'placed':
        existing = Placement.query.filter_by(student_id=application.student_id, drive_id=drive.id).first()
        if not existing:
            joining_date = None
            if data.get("joining_date"):
                try:
                    joining_date = parse_iso_datetime(data['joining_date']).date()
                except ValueError:
                    return jsonify({'message': "Joining date must be in ISO format"}), 400
            placement = Placement(
                student_id=application.student_id,
                company_id=company.id,
                drive_id=drive.id,
                job_title=data.get('job_title', drive.job_title).strip() or drive.job_title,
                salary=data.get('salary', drive.salary).strip() or drive.salary,
                joining_date=joining_date
            )
            db.session.add(placement)
    db.session.commit()
    cache.clear()
    return jsonify({'message': 'Application updated successfully', 'application': application.to_dict()}), 200

@company_bp.route("/drives/<int:drive_id>/action", methods=["POST"])
@company_required
def company_drive_action(drive_id):
    company = get_company_profile()

    drive = Drive.query.filter_by(
        id=drive_id,
        company_id=company.id
    ).first_or_404()

    data = request.get_json()
    action = data.get("action")

    if action == "close":
        drive.status = "closed"
        db.session.commit()
        cache.clear()
        return jsonify({"message": "Drive closed successfully"})

    if action == "remove":
        applications_count = Application.query.filter_by(drive_id=drive.id).count()

        if applications_count > 0:
            drive.status = "closed"
            db.session.commit()
            cache.clear()
            return jsonify({
                "message": "Drive had applications, so it was closed instead of deleted"
            })

        db.session.delete(drive)
        db.session.commit()
        cache.clear()
        return jsonify({"message": "Drive removed successfully"})

    return jsonify({"message": "Invalid action"}), 400
#Milestone-PPA-V2 Company-Dashboard-Management
