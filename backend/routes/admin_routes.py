from flask import Blueprint, current_app, jsonify
from sqlalchemy import or_

from clock import utc_now
from extensions import db
from models import Application, CompanyProfile, Drive, OutboxMail, Placement, StudentProfile, User
from routes.auth_routes import read_student_fields
from routes.helpers import (
    BadInput, admin_required, cached_answer, read_json, read_search, save_changes,
)

admin_bp = Blueprint('admin', __name__)

DEMO_ACCOUNT = 'This account belongs to the demo login, so it stays as it is. Try it with another one.'


def matches(search, *columns):
    return or_(*(column.icontains(search, autoescape=True) for column in columns))


@admin_bp.route('/dashboard', methods=['GET'])
@admin_required
def dashboard():
    return jsonify(cached_answer('admin_dashboard', build_dashboard, timeout=120)), 200


def build_dashboard():
    stages = dict(db.session.query(Application.status, db.func.count(Application.id)).group_by(Application.status).tuples())
    students = dict(db.session.query(StudentProfile.branch, db.func.count(StudentProfile.id)).group_by(StudentProfile.branch).tuples())
    placed = dict(
        db.session.query(StudentProfile.branch, db.func.count(db.distinct(Placement.student_id)))
        .join(Placement, Placement.student_id == StudentProfile.id).group_by(StudentProfile.branch).tuples())
    waiting_companies = CompanyProfile.query.filter_by(approval_status='pending').order_by(CompanyProfile.id).all()
    waiting_drives = Drive.query.filter_by(status='pending').order_by(Drive.application_deadline).all()
    return {
        "total_students": sum(students.values()),
        "total_companies": CompanyProfile.query.count(),
        "total_drives": Drive.query.count(),
        "total_applications": sum(stages.values()),
        "pending_companies": len(waiting_companies),
        "pending_drives": len(waiting_drives),
        "placed_students": sum(placed.values()),
        "stages": stages,
        "branches": [
            {'branch': branch, 'students': number, 'placed': placed.get(branch, 0)}
            for branch, number in sorted(students.items(), key=lambda item: (-item[1], item[0]))
        ],
        "waiting": {
            'companies': [item.to_dict() for item in waiting_companies[:5]],
            'drives': [item.to_dict() for item in waiting_drives[:5]],
        },
    }


@admin_bp.route('/companies', methods=['GET'])
@admin_required
def list_companies():
    search = read_search()
    status = read_search('status')

    query = CompanyProfile.query.join(CompanyProfile.user)
    if search:
        query = query.filter(matches(search, User.name, User.email, CompanyProfile.industry, CompanyProfile.location))
    if status == 'blacklisted':
        query = query.filter(User.is_active.is_not(True))
    elif status:
        query = query.filter(CompanyProfile.approval_status == status)

    companies = query.order_by(CompanyProfile.id.desc()).all()
    return jsonify([item.to_dict() for item in companies]), 200


@admin_bp.route('/companies/<int:company_id>/action', methods=['POST'])
@admin_required
def company_action(company_id):
    company = db.get_or_404(CompanyProfile, company_id)
    action = read_json().get("action", "")
    if action not in ('approve', 'reject', 'blacklist', 'unblacklist'):
        raise BadInput('Invalid action')
    if company.user.is_demo:
        raise BadInput(DEMO_ACCOUNT)

    if action == "approve":
        company.approval_status = "approved"
    elif action == "reject":
        company.approval_status = "rejected"
    elif action == 'blacklist':
        company.user.is_active = False
    elif action == "unblacklist":
        company.user.is_active = True

    # Drives stop with their company, and go back to what they were when it returns.
    in_good_standing = company.user.is_active and company.approval_status == 'approved'
    for drive in company.drives:
        if in_good_standing:
            drive.restore()
        elif action in ('blacklist', 'reject'):
            drive.cancel()
    save_changes()
    return jsonify({'message': 'Company updated successfully', 'company': company.to_dict()}), 200


@admin_bp.route('/drives', methods=['GET'])
@admin_required
def list_drives():
    search = read_search()
    status = read_search('status')

    query = Drive.query.join(Drive.company).join(CompanyProfile.user)
    if search:
        query = query.filter(matches(search, Drive.job_title, Drive.job_description, User.name))
    if status:
        query = query.filter(Drive.status == status)

    drives = query.order_by(Drive.id.desc()).all()
    return jsonify([item.to_dict() for item in drives]), 200


@admin_bp.route('/drives/<int:drive_id>/action', methods=['POST'])
@admin_required
def drive_action(drive_id):
    drive = db.get_or_404(Drive, drive_id)
    action = read_json().get("action", "")
    if action not in ('approve', 'reject', 'close'):
        raise BadInput('Invalid action for the drive')
    if drive.status == 'cancelled':
        raise BadInput('The company of this drive is not active, so the drive stays cancelled.')

    if action == "approve":
        if drive.company.approval_status != 'approved':
            raise BadInput('Approve the company first.')
        if drive.application_deadline <= utc_now():
            raise BadInput('The deadline of this drive has passed, so students could not apply.')
        drive.status = "approved"
    elif action == "reject":
        drive.status = "rejected"
    elif action == "close":
        drive.status = "closed"

    save_changes()
    return jsonify({"message": "Drive updated successfully", "drive": drive.to_dict()}), 200


@admin_bp.route('/students', methods=['GET'])
@admin_required
def list_students():
    search = read_search()
    status = read_search('status')

    query = StudentProfile.query.join(StudentProfile.user)
    if search:
        query = query.filter(matches(search, User.name, User.email, StudentProfile.branch, StudentProfile.roll_no))
    if status == 'blacklisted':
        query = query.filter(User.is_active.is_not(True))
    elif status == 'active':
        query = query.filter(User.is_active.is_(True))

    students = query.order_by(StudentProfile.id.desc()).all()
    applied = dict(db.session.query(Application.student_id, db.func.count(Application.id)).group_by(Application.student_id).tuples())
    placed = {row.student_id for row in db.session.query(Placement.student_id)}
    return jsonify([
        {**item.to_dict(), 'application_count': applied.get(item.id, 0), 'is_placed': item.id in placed} for item in students
    ]), 200


@admin_bp.route('/students/<int:student_id>', methods=['PUT'])
@admin_required
def correct_student(student_id):
    """Students cannot change these once they have applied, so somebody must be able to put a mistake right."""
    student = db.get_or_404(StudentProfile, student_id)
    now = {'branch': student.branch, 'cgpa': student.cgpa, 'year': student.year}
    for field, value in read_student_fields({**now, **read_json()}).items():
        setattr(student, field, value)
    save_changes()
    return jsonify({'message': 'Student updated successfully', 'student': student.to_dict()}), 200


@admin_bp.route('/students/<int:student_id>/action', methods=['POST'])
@admin_required
def student_action(student_id):
    student = db.get_or_404(StudentProfile, student_id)
    action = read_json().get("action", "")
    if action not in ('blacklist', 'unblacklist'):
        raise BadInput('Invalid action')
    if student.user.is_demo:
        raise BadInput(DEMO_ACCOUNT)

    student.user.is_active = action == "unblacklist"
    save_changes()
    return jsonify({'message': 'Student updated successfully', 'student': student.to_dict()}), 200


@admin_bp.route('/applications', methods=['GET'])
@admin_required
def list_applications():
    search = read_search()
    status = read_search('status')

    query = Application.query.join(Application.student).join(StudentProfile.user).join(Application.drive)
    if search:
        company_user = db.aliased(User)
        query = query.join(Drive.company).join(company_user, company_user.id == CompanyProfile.user_id).filter(
            matches(search, User.name, StudentProfile.roll_no, Drive.job_title, company_user.name))
    if status:
        query = query.filter(Application.status == status)

    applications = query.order_by(Application.updated_at.desc()).all()
    return jsonify([app.to_company_dict() for app in applications]), 200


@admin_bp.route('/reports/monthly/send', methods=['POST'])
@admin_required
def send_report_now():
    from tasks import send_monthly_report

    try:
        task = send_monthly_report.delay()
    except Exception:
        # Redis went away after the start. Do the work here instead.
        current_app.logger.warning('No broker for the report, running it directly')
        task = send_monthly_report.apply()
    done = task.ready() if current_app.config['REDIS_READY'] is False else False
    message = "The monthly report is in the outbox." if done else "Monthly report job started"
    return jsonify({"message": message, "task_id": task.id}), 202


@admin_bp.route('/mail', methods=['GET'])
@admin_required
def list_mail():
    """The outbox: what was sent, or in the demo what would have been sent."""
    search = read_search()
    query = OutboxMail.query.options(db.defer(OutboxMail.body), db.defer(OutboxMail.html))
    if search:
        query = query.filter(matches(search, OutboxMail.recipient, OutboxMail.subject))
    records = query.order_by(OutboxMail.created_at.desc(), OutboxMail.id.desc()).limit(300).all()
    return jsonify({'live': current_app.config['MAIL_LIVE'], 'mails': [item.to_dict() for item in records]}), 200


@admin_bp.route('/mail/<int:mail_id>', methods=['GET'])
@admin_required
def read_mail(mail_id):
    record = db.get_or_404(OutboxMail, mail_id)
    return jsonify({**record.to_dict(), 'body': record.body, 'html': record.html}), 200
#Milestone-PPA-V2 Admin-Dashboard-Management
