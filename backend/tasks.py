import csv
import io
from datetime import timedelta

from celery.schedules import crontab
from flask import current_app, render_template
from werkzeug.utils import secure_filename

from clock import from_ist, show_time, to_ist, utc_now
from extensions import celery, db
from mailer import delete_old_mail, send_mail
from models import Application, CompanyProfile, Drive, Export, Placement, StudentProfile, User
from routes.helpers import check_drive_eligibility, open_drives


@celery.task(name="tasks.send_daily_reminders")
def send_daily_reminders():
    now = utc_now()
    deadline_cutoff = now + timedelta(days=current_app.config['REMINDER_DEADLINE_DAYS'])
    interview_cutoff = now + timedelta(days=current_app.config['REMINDER_INTERVIEW_DAYS'])

    closing_drives = open_drives().filter(Drive.application_deadline <= deadline_cutoff).all()
    interviews = {}
    for app in Application.query.filter(
        Application.status == 'interview_scheduled', Application.interview_datetime.between(now, interview_cutoff)
    ).order_by(Application.interview_datetime):
        interviews.setdefault(app.student_id, []).append(app)
    applied = set(db.session.query(Application.student_id, Application.drive_id).tuples())

    written = 0
    for student in StudentProfile.query.join(StudentProfile.user).filter(User.is_active.is_(True)).all():
        upcoming_drives = [
            drive for drive in closing_drives
            if (student.id, drive.id) not in applied and check_drive_eligibility(student, drive)[0]
        ]
        scheduled_interviews = interviews.get(student.id, [])
        if not upcoming_drives and not scheduled_interviews:
            continue

        body = render_template(
            'daily_reminder.txt', name=student.user.name, drives=upcoming_drives, interviews=scheduled_interviews,
            show_time=show_time)
        send_mail(student.user.email, reminder_subject(upcoming_drives, scheduled_interviews), body=body)
        written += 1

    delete_old_mail()
    db.session.commit()
    return f"Wrote reminders to {written} students."


def reminder_subject(drives, interviews):
    parts = []
    if interviews:
        parts.append('1 interview' if len(interviews) == 1 else f'{len(interviews)} interviews')
    if drives:
        parts.append('1 drive closing soon' if len(drives) == 1 else f'{len(drives)} drives closing soon')
    return 'Placement Portal: ' + ' and '.join(parts)


def month_before(day):
    """The first moment of last month and of this month, in Indian time."""
    this_month = day.replace(day=1, hour=0, minute=0, second=0, microsecond=0, tzinfo=None)
    last_month = (this_month - timedelta(days=1)).replace(day=1)
    return last_month, this_month


def monthly_figures():
    start, end = month_before(to_ist(utc_now()))
    since, until = from_ist(start), from_ist(end)

    def in_month(column):
        return column >= since, column < until

    return {
        'month': start.strftime('%B %Y'),
        'generated_on': show_time(utc_now()),
        'last_month': [
            ('New drives', Drive.query.filter(*in_month(Drive.created_at)).count()),
            ('Applications', Application.query.filter(*in_month(Application.applied_at)).count()),
            ('Students placed', Placement.query.filter(*in_month(Placement.created_at)).count()),
        ],
        'totals': [
            ('Total drives', Drive.query.count()),
            ('Total applications', Application.query.count()),
            ('Shortlisted or interview scheduled',
             Application.query.filter(Application.status.in_(["shortlisted", "interview_scheduled"])).count()),
            ('Selected or placed', Application.query.filter(Application.status.in_(["selected", "placed"])).count()),
            ('Pending companies', CompanyProfile.query.filter_by(approval_status="pending").count()),
            ('Pending drives', Drive.query.filter_by(status="pending").count()),
        ],
    }


@celery.task(name="tasks.send_monthly_report")
def send_monthly_report():
    # In the demo the report goes to the shared admin only, so that nobody reads the owner's address there.
    admins = User.query.filter_by(role="admin", is_active=True)
    if current_app.config['DEMO']:
        admins = admins.filter(User.is_demo.is_(True))
    figures = monthly_figures()
    html = render_template('monthly_report.html', **figures)
    records = [send_mail(admin.email, f"Placement report for {figures['month']}", html=html) for admin in admins.all()]
    db.session.commit()
    if not records:
        return "Admin not found"
    return "Monthly report could not be sent" if any(record.status == 'failed' for record in records) else "Monthly report written"


@celery.task(name="tasks.export_student_applications_csv")
def export_student_applications_csv(export_id):
    record = db.session.get(Export, export_id)
    if not record or record.status == 'done':
        return None
    try:
        student = db.session.get(StudentProfile, record.student_id)
        record.data = applications_csv(student)
        record.filename = export_filename(student)
        record.status = 'done'
        send_mail(
            student.user.email, "Your CSV export is ready",
            body=f"Hello {student.user.name},\n\nThe CSV file with your applications is ready. "
                 "You can download it from your dashboard for one day.\n\nPlacement Portal")
        db.session.commit()
    except Exception:
        db.session.rollback()
        current_app.logger.exception('The CSV export failed')
        record = db.session.get(Export, export_id)
        record.status = 'failed'
        db.session.commit()
    return record.filename


def safe_cell(value):
    """A spreadsheet runs a cell that starts like a formula, and some of these cells are typed by other people."""
    value = '' if value is None else str(value)
    return f"'{value}" if value[:1] in ('=', '+', '-', '@', '\t', '\r') else value


def applications_csv(student):
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["Student ID", "Student Name", "Company Name", "Drive(Job title)", "Application Status", "Applied At",
                     "Interview Date", "Feedback"])
    for app in Application.query.filter_by(student_id=student.id).order_by(Application.applied_at.desc()):
        writer.writerow([safe_cell(cell) for cell in (
            student.roll_no, student.user.name, app.drive.company.user.name, app.drive.job_title,
            app.status.replace('_', ' '), show_time(app.applied_at), show_time(app.interview_datetime), app.feedback)])
    # The mark at the start tells Excel that names are in UTF-8.
    return ('\ufeff' + output.getvalue()).encode('utf-8')


def export_filename(student):
    return f"applications_{secure_filename(student.roll_no) or student.id}_{to_ist(utc_now()).strftime('%Y%m%d%H%M%S')}.csv"


celery.conf.timezone = "Asia/Kolkata"
celery.conf.beat_schedule = {
    "daily_reminders": {
        "task": "tasks.send_daily_reminders",
        "schedule": crontab(hour=8, minute=0)
    },
    "monthly_report": {
        'task': "tasks.send_monthly_report",
        'schedule': crontab(hour=8, minute=15, day_of_month=1)
    },
}
