from datetime import timedelta

from flask import Blueprint, jsonify
from sqlalchemy.exc import IntegrityError

from clock import iso, utc_now
from extensions import db
from models import APPLICATION_STATUSES, Application, Drive, Placement
from routes.helpers import (
    BadInput, company_required, get_current_user, read_json, read_number, read_phone, read_text, read_time, read_website,
    save_changes,
)

company_bp = Blueprint('company', __name__)

INTERVIEW_DAYS = 7


def get_company_profile():
    return get_current_user().company_profile


def my_drive_list(company):
    return Drive.query.filter_by(company_id=company.id).order_by(Drive.id.desc()).all()


def get_my_drive(drive_id):
    """A drive of this company. One of another company looks the same as one that does not exist."""
    return Drive.query.filter_by(id=drive_id, company_id=get_company_profile().id).first_or_404()


@company_bp.route('/dashboard', methods=['GET'])
@company_required
def dashboard():
    company = get_company_profile()
    drives = my_drive_list(company)
    counts = {}
    for drive_id, status, number in (
        db.session.query(Application.drive_id, Application.status, db.func.count(Application.id))
        .join(Drive, Drive.id == Application.drive_id).filter(Drive.company_id == company.id)
        .group_by(Application.drive_id, Application.status)
    ):
        counts.setdefault(drive_id, {})[status] = number

    def total(*statuses):
        return sum(number for stages in counts.values() for status, number in stages.items() if status in statuses)

    now = utc_now()
    interviews = Application.query.join(Application.drive).filter(
        Drive.company_id == company.id, Application.status == 'interview_scheduled',
        Application.interview_datetime.between(now - timedelta(hours=1), now + timedelta(days=INTERVIEW_DAYS))
    ).order_by(Application.interview_datetime).all()

    return jsonify({
        'company': company.to_dict(),
        "stats": {
            "total_drives": len(drives),
            "total_applications": total(*APPLICATION_STATUSES),
            "total_shortlisted": total('shortlisted', 'interview_scheduled'),
            "total_placed": total('placed')
        },
        "interviews": [
            {'application_id': app.id, 'drive_id': app.drive_id, 'at': iso(app.interview_datetime),
             'student_name': app.student.user.name, 'job_title': app.drive.job_title}
            for app in interviews
        ],
        "drives": [{**drive.to_dict(), 'stages': counts.get(drive.id, {})} for drive in drives]
    }), 200


@company_bp.route('/drives', methods=['GET'])
@company_required
def list_drives():
    return jsonify([drive.to_dict() for drive in my_drive_list(get_company_profile())]), 200


def read_drive(data):
    fields = {
        'job_title': read_text(data, 'job_title', 100, required=True),
        'job_description': read_text(data, 'job_description', 5000, required=True),
        'required_skills': read_text(data, 'required_skills', 500),
        'eligible_branches': read_text(data, 'eligible_branches', 200) or 'all',
        'salary': read_text(data, 'salary', 50),
        'min_cgpa': read_number(data, 'min_cgpa', 0, 10, 'Minimum CGPA', default=0.0),
        'eligible_year': read_number(data, 'eligible_year', 0, 6, 'Eligible year', default=0, whole=True),
        'application_deadline': read_time(data, 'application_deadline', 'Application deadline'),
    }
    if not fields['application_deadline']:
        raise BadInput('Application deadline is required')
    if fields['application_deadline'] <= utc_now():
        raise BadInput("Application deadline must be in the future")
    return fields


@company_bp.route('/drives', methods=["POST"])
@company_required
def create_drive():
    drive = Drive(company_id=get_company_profile().id, status='pending', **read_drive(read_json()))
    db.session.add(drive)
    save_changes()
    return jsonify({'message': 'Drive created. The placement office will look at it before students can see it.',
                    'drive': drive.to_dict()}), 201


@company_bp.route('/drives/<int:drive_id>', methods=['PUT'])
@company_required
def edit_drive(drive_id):
    drive = get_my_drive(drive_id)
    if drive.status not in ('pending', 'rejected'):
        raise BadInput('Students have already seen this drive, so it can no longer be changed.')
    for field, value in read_drive(read_json()).items():
        setattr(drive, field, value)
    drive.status = 'pending'
    save_changes()
    return jsonify({'message': 'Drive saved. It is waiting for the placement office.', 'drive': drive.to_dict()}), 200


@company_bp.route('/profile', methods=['GET'])
@company_required
def get_profile():
    return jsonify(get_company_profile().to_dict()), 200


@company_bp.route('/profile', methods=['PUT'])
@company_required
def update_profile():
    company = get_company_profile()
    data = read_json()
    if 'name' in data:
        name = read_text(data, 'name', 100, 'Company name', required=True)
        if company.user.is_demo and name != company.user.name:
            raise BadInput('The demo accounts are shared, so their name stays as it is.')
        company.user.name = name
    for field, limit in (('industry', 100), ('location', 100), ('description', 2000)):
        if field in data:
            setattr(company, field, read_text(data, field, limit))
    if 'hr_contact' in data:
        company.hr_contact = read_phone(data, 'hr_contact', 'HR contact')
    if 'website' in data:
        company.website = read_website(data)
    save_changes()
    return jsonify({'message': "Profile updated successfully", "company": company.to_dict()}), 200


@company_bp.route('/drives/<int:drive_id>/applications', methods=['GET'])
@company_required
def drive_applications(drive_id):
    drive = get_my_drive(drive_id)
    applications = Application.query.filter_by(drive_id=drive.id).order_by(Application.updated_at.desc()).all()
    placements = {record.student_id: record.to_dict() for record in Placement.query.filter_by(drive_id=drive.id)}
    return jsonify({"drive": drive.to_dict(), "applications": [
        {**app.to_company_dict(), 'placement': placements.get(app.student_id)} for app in applications
    ]}), 200


@company_bp.route('/applications/<int:application_id>', methods=['PUT'])
@company_required
def update_application(application_id):
    company = get_company_profile()
    data = read_json()
    # Two people of one company may move the same candidate. The second one waits here and then sees the new state.
    application = (
        Application.query.join(Application.drive)
        .filter(Application.id == application_id, Drive.company_id == company.id)
        .with_for_update(of=Application).populate_existing().first_or_404()
    )
    drive = application.drive
    placement = Placement.query.filter_by(student_id=application.student_id, drive_id=drive.id).first()

    if data.get('updated_at') and data['updated_at'] != iso(application.updated_at):
        db.session.rollback()
        return jsonify({'message': 'Somebody changed this application a moment ago. Look again before you save.',
                        'code': 'changed'}), 409

    status = data.get('status', application.status)
    if status not in APPLICATION_STATUSES:
        raise BadInput(f"Invalid status. Valid statuses are: {', '.join(APPLICATION_STATUSES)}")
    if not application.student.user.is_active and status not in (application.status, 'rejected'):
        raise BadInput('The placement office has blacklisted this student.')

    if 'interview_datetime' in data:
        interview = read_time(data, 'interview_datetime', 'Interview time')
        if interview and interview != application.interview_datetime and interview <= utc_now():
            raise BadInput('The interview must be in the future.')
        application.interview_datetime = interview
    if status == 'interview_scheduled' and not application.interview_datetime:
        raise BadInput('Choose a date and time for the interview.')
    if 'feedback' in data:
        application.feedback = read_text(data, 'feedback', 2000)

    if status == 'placed':
        if not placement:
            placement = Placement(student_id=application.student_id, company_id=company.id, drive_id=drive.id,
                                  job_title=drive.job_title, salary=drive.salary)
            db.session.add(placement)
        placement.job_title = read_text(data, 'job_title', 100) or placement.job_title
        placement.salary = read_text(data, 'salary', 50) or placement.salary
        if 'joining_date' in data:
            placement.joining_date = read_time(data, 'joining_date', 'Joining date')
    elif placement:
        # Taken back: the student must not keep a placement that is no longer there.
        db.session.delete(placement)
        placement = None

    application.status = status
    application.updated_at = utc_now()
    try:
        save_changes()
    except IntegrityError:
        db.session.rollback()
        return jsonify({'message': 'Somebody changed this application a moment ago.', 'code': 'changed'}), 409
    return jsonify({'message': 'Application updated successfully', 'application': {
        **application.to_company_dict(), 'placement': placement.to_dict() if placement else None}}), 200


@company_bp.route("/drives/<int:drive_id>/action", methods=["POST"])
@company_required
def company_drive_action(drive_id):
    drive = get_my_drive(drive_id)
    action = read_json().get("action")

    if action == "close":
        if drive.status != 'approved':
            raise BadInput('Only an open drive can be closed.')
        drive.status = "closed"
        save_changes()
        return jsonify({"message": "Drive closed successfully"})

    if action == "remove":
        if drive.applicant_count:
            if drive.status == 'approved':
                drive.status = "closed"
                save_changes()
            return jsonify({"message": "Drive had applications, so it was closed instead of deleted"})
        db.session.delete(drive)
        try:
            save_changes()
        except IntegrityError:
            db.session.rollback()
            return jsonify({'message': 'Somebody applied a moment ago, so the drive stays.', 'code': 'changed'}), 409
        return jsonify({"message": "Drive removed successfully"})

    raise BadInput('Invalid action')
#Milestone-PPA-V2 Company-Dashboard-Management
