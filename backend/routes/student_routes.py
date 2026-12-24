import secrets
from datetime import timedelta

from flask import Blueprint, Response, current_app, jsonify, render_template, request
from sqlalchemy import or_
from sqlalchemy.exc import IntegrityError
from werkzeug.utils import secure_filename

from clock import iso, show_day, show_time, utc_now
from extensions import db
from models import Application, CompanyProfile, Drive, Export, Placement, ResumeFile, User
from routes.auth_routes import read_student_fields
from routes.helpers import (
    BadInput, cached_answer, check_drive_eligibility, get_current_user, open_drives, read_json, read_phone, read_search,
    read_text, save_changes, student_required,
)

student_bp = Blueprint('student', __name__)

AGENDA_DAYS = 14


def get_student_profile():
    return get_current_user().student_profile


def my_application_list(student):
    return Application.query.filter_by(student_id=student.id).order_by(Application.updated_at.desc()).all()


def my_placement_list(student):
    return Placement.query.filter_by(student_id=student.id).order_by(Placement.id.desc()).all()


@student_bp.route('/dashboard', methods=['GET'])
@student_required
def dashboard():
    student = get_student_profile()
    applications = my_application_list(student)
    placements = my_placement_list(student)

    return jsonify(
        {
            "profile": student.to_dict(),
            "stats": {
                "applications": len(applications),
                "shortlisted": sum(1 for app in applications if app.status in ['shortlisted', 'interview_scheduled']),
                "selected": sum(1 for app in applications if app.status in ['placed', 'selected']),
                "placements": len(placements)
            },
            "agenda": build_agenda(student, applications),
            "applications": [app.to_dict() for app in applications],
            "placements": [placement_dict(item) for item in placements]
        }
    ), 200


def build_agenda(student, applications):
    """What the next two weeks hold: interviews, and deadlines of drives this student could still apply to."""
    now, end = utc_now(), utc_now() + timedelta(days=AGENDA_DAYS)
    items = [
        {'kind': 'interview', 'at': iso(app.interview_datetime), 'drive_id': app.drive_id,
         'job_title': app.drive.job_title, 'company_name': app.drive.company.user.name}
        for app in applications
        if app.status == 'interview_scheduled' and app.interview_datetime
        and now - timedelta(hours=1) <= app.interview_datetime <= end
    ]
    applied_ids = {app.drive_id for app in applications}
    for drive in open_drives().filter(Drive.application_deadline <= end):
        if drive.id not in applied_ids and check_drive_eligibility(student, drive)[0]:
            items.append({'kind': 'deadline', 'at': iso(drive.application_deadline), 'drive_id': drive.id,
                          'job_title': drive.job_title, 'company_name': drive.company.user.name})
    return sorted(items, key=lambda item: item['at'])


@student_bp.route('/drives', methods=['GET'])
@student_required
def list_drives():
    student = get_student_profile()
    search = read_search()
    eligible_only = request.args.get('eligible_only', 'false').lower() == 'true'

    def build():
        query = open_drives()
        if search:
            query = query.filter(
                or_(Drive.job_title.icontains(search, autoescape=True),
                    Drive.job_description.icontains(search, autoescape=True),
                    Drive.required_skills.icontains(search, autoescape=True),
                    CompanyProfile.location.icontains(search, autoescape=True),
                    User.name.icontains(search, autoescape=True))
            )
        applied = {app.drive_id: app.status for app in student.applications}
        items = []
        for drive in query.all():
            is_eligible, message = check_drive_eligibility(student, drive)
            item = drive.to_dict()
            item['already_applied'] = drive.id in applied
            item['application_status'] = applied.get(drive.id)
            item['eligible'] = is_eligible
            item['eligibility_message'] = message
            items.append(item)
        return items

    # The student is part of the name: what one person may see is never handed to another.
    items = cached_answer(f'student_{student.id}_drives_{search.lower()}', build, timeout=90)
    now = iso(utc_now())
    return jsonify([
        item for item in items
        if item['application_deadline'] >= now and (item['eligible'] or not eligible_only)
    ]), 200


@student_bp.route('/drives/<int:drive_id>/apply', methods=['POST'])
@student_required
def apply_drive(drive_id):
    student = get_student_profile()
    drive = db.get_or_404(Drive, drive_id)

    if Application.query.filter_by(student_id=student.id, drive_id=drive.id).first():
        raise BadInput('You have already applied for this drive')
    if drive.application_deadline < utc_now():
        raise BadInput('Application deadline has passed')
    if not open_drives().filter(Drive.id == drive.id).first():
        raise BadInput('This drive is not open for applications')

    is_eligible, message = check_drive_eligibility(student, drive)
    if not is_eligible:
        raise BadInput(message)

    application = Application(student_id=student.id, drive_id=drive.id)
    db.session.add(application)
    try:
        save_changes()
    except IntegrityError:
        # A double click, or two tabs: the database keeps only the first one.
        db.session.rollback()
        raise BadInput('You have already applied for this drive')
    return jsonify({'message': "Application submitted successfully", "application": application.to_dict()}), 201


def own_profile(student):
    # Companies have relied on these once somebody applied, so only the placement office can change them then.
    applied = db.session.query(Application.id).filter_by(student_id=student.id).first() is not None
    return {**student.to_dict(), 'marks_locked': applied}


@student_bp.route('/profile', methods=['GET'])
@student_required
def get_profile():
    return jsonify(own_profile(get_student_profile())), 200


@student_bp.route('/profile', methods=['PUT'])
@student_required
def update_profile():
    student = get_student_profile()
    data = read_json()

    if 'name' in data:
        name = read_text(data, 'name', 100, 'Name', required=True)
        if student.user.is_demo and name != student.user.name:
            raise BadInput('The demo accounts are shared, so their name stays as it is.')
        student.user.name = name
    if 'phone' in data:
        student.phone = read_phone(data, 'phone', 'Phone number')
    if 'skills' in data:
        student.skills = read_text(data, 'skills', 500)
    if 'education' in data:
        student.education = read_text(data, 'education', 1000)

    now = {'branch': student.branch, 'cgpa': student.cgpa, 'year': student.year}
    if any(key in data and str(data[key]).strip() != str(now[key]) for key in now):
        wanted = read_student_fields({**now, **data})
        if wanted != now and own_profile(student)['marks_locked']:
            raise BadInput('You have already applied with this branch, year and CGPA. Ask the placement office to correct them.')
        for field, value in wanted.items():
            setattr(student, field, value)
    save_changes()
    return jsonify({'message': 'Profile updated successfully', 'profile': own_profile(student)}), 200


ALLOWED_EXTENSIONS = {'pdf', 'doc', 'docx'}


def resume_kind(data):
    """What the file really is, whatever it is called."""
    if data.startswith(b'%PDF-'):
        return 'pdf'
    if data.startswith(b'\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1'):
        return 'doc'
    if data.startswith(b'PK\x03\x04') and b'word/' in data:
        return 'docx'
    return None


@student_bp.route('/profile/resume', methods=['POST'])
@student_required
def upload_resume():
    student = get_student_profile()
    uploaded_file = request.files.get('resume')
    if not uploaded_file or uploaded_file.filename == "":
        raise BadInput('Please choose a file')

    limit = current_app.config['MAX_RESUME_BYTES']
    data = uploaded_file.read(limit + 1)
    if len(data) > limit:
        raise BadInput('The file can have at most 2 MB.')
    extension = uploaded_file.filename.rsplit('.', 1)[-1].lower()
    if extension not in ALLOWED_EXTENSIONS or resume_kind(data) != extension:
        raise BadInput('Only pdf, doc and docx files are allowed.')

    stem = secure_filename(uploaded_file.filename.rsplit('.', 1)[0])[:80] or 'resume'
    student.resume_filename = f'{stem}.{extension}'
    record = student.resume or ResumeFile(student_id=student.id)
    record.kind, record.data, record.uploaded_at = extension, data, utc_now()
    db.session.add(record)
    save_changes()
    return jsonify({'message': "Resume uploaded successfully", "filename": student.resume_filename}), 200


@student_bp.route("/applications", methods=["GET"])
@student_required
def my_applications():
    return jsonify([item.to_dict() for item in my_application_list(get_student_profile())]), 200


@student_bp.route("/placements/<int:placement_id>/confirmation", methods=['GET'])
@student_required
def placement_confirmation(placement_id):
    record = db.get_or_404(Placement, placement_id)
    if record.student_id != get_student_profile().id:
        return jsonify({'message': 'This placement belongs to another student.'}), 403

    html = render_template(
        'placement_confirmation.html', record=record, joining_date=show_day(record.joining_date) or 'To be announced',
        generated_on=show_time(utc_now()))
    headers = {
        "Content-Type": "text/html; charset=utf-8",
        "Content-Disposition": f"attachment; filename=placement_confirmation_{record.id}.html"
    }
    return Response(html, headers=headers)


def placement_dict(record):
    return {**record.to_dict(), 'confirmation_url': f"/api/student/placements/{record.id}/confirmation"}


@student_bp.route("/placements", methods=['GET'])
@student_required
def my_placements():
    return jsonify([placement_dict(record) for record in my_placement_list(get_student_profile())]), 200


@student_bp.route("/export/applications", methods=["POST"])
@student_required
def export_applications():
    from tasks import export_student_applications_csv

    student = get_student_profile()
    Export.query.filter(Export.student_id == student.id, Export.created_at < utc_now() - timedelta(days=1)).delete()
    record = Export(id=secrets.token_hex(16), student_id=student.id)
    db.session.add(record)
    db.session.commit()

    try:
        export_student_applications_csv.apply_async(args=[record.id], task_id=record.id)
    except Exception:
        # Redis went away after the start. Do the work here instead.
        current_app.logger.warning('No broker for the export, running it directly')
        export_student_applications_csv(record.id)
    db.session.refresh(record)
    return jsonify({"message": "Export started", "task_id": record.id, **export_dict(record)}), 202


def export_dict(record):
    return {'status': record.status, 'filename': record.filename}


@student_bp.route("/export/<task_id>", methods=["GET"])
@student_required
def export_status(task_id):
    record = Export.query.filter_by(id=task_id, student_id=get_student_profile().id).first_or_404()
    return jsonify(export_dict(record)), 200


@student_bp.route("/export/download/<filename>", methods=["GET"])
@student_required
def download_export(filename):
    record = Export.query.filter_by(filename=filename, student_id=get_student_profile().id, status='done').first_or_404()
    return Response(record.data, headers={
        "Content-Type": "text/csv; charset=utf-8",
        "Content-Disposition": f"attachment; filename={record.filename}"
    })

#Milestone-PPA-V2 Student-Dashboard-Management
