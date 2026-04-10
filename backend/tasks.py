import csv
import io
import os 
from datetime import datetime, timedelta

from celery.schedules import crontab 
from flask import current_app
from flask_mail import Message 
from extensions import celery, mail 
from routes.helpers import check_drive_eligibility
from models import Application, CompanyProfile, Drive, StudentProfile, User 

@celery.task(name="tasks.send_daily_reminders")
def send_daily_reminders():
    students = StudentProfile.query.all()
    now = datetime.utcnow()
    deadline_cutoff = now + timedelta(days=30)
    interview_cutoff = now + timedelta(days=10)
    sent_count = 0

    for student in students:
        user = User.query.get(student.user_id)
        if not user or not user.email or not user.is_active:
            continue

        upcoming_drives = []
        approved_drives = Drive.query.filter(
            Drive.status == "approved",
            Drive.application_deadline >= now,
            Drive.application_deadline <= deadline_cutoff
        ).all()

        applied_ids = {item.drive_id for item in student.applications}
        for drive in approved_drives:
            is_eligible, _ = check_drive_eligibility(student, drive)
            if is_eligible and drive.id not in applied_ids:
                upcoming_drives.append(drive)

        interview_apps = Application.query.filter_by(student_id=student.id).all()
        scheduled_interviews = []
        for item in interview_apps:
            if item.interview_datetime and now <= item.interview_datetime <= interview_cutoff:
                scheduled_interviews.append(item)

        if not upcoming_drives and not scheduled_interviews:
            continue 

        drive_text = ""
        if upcoming_drives:
            drive_text = "\n".join([f"- {drive.job_title} at {drive.company.user.name} Deadline: {drive.application_deadline.strftime('%d-%m-%Y')}" for drive in upcoming_drives])

        interview_text = ""
        if scheduled_interviews:
            interview_text = "\n".join([f"- {app.drive.job_title} at {app.drive.company.user.name} (Interview: {app.interview_datetime.strftime('%d-%m-%Y %H:%M')})" for app in scheduled_interviews])

        drive_section = drive_text if drive_text else "No new placement drive reminders."
        interview_section = interview_text if interview_text else "No upcoming interviews."

        body = (
            f"Hello {user.name}, \n\n"
            f"Upcoming Placement Drives reminders:\n{drive_section}\n\n"
            f"Scheduled interviews:\n{interview_section}\n\n"
            f"Warm regards,\n Placement Portal Team"
        )
        try:
            msg = Message(subject="Placement Portal Daily Reminder", recipients=[user.email], body=body)
            mail.send(msg)
            sent_count += 1
        except Exception as error:
            print("Daily reminder error:", error)

    return f"Sent reminders to {sent_count} students."

@celery.task(name="tasks.send_monthly_report")
def send_monthly_report():
    admin = User.query.filter_by(role="admin").first()
    if not admin:
        return "Admin not found"

    drives_count = Drive.query.count()
    applications_count = Application.query.count()
    shortlisted_count = Application.query.filter(Application.status.in_(["shortlisted", "interview_scheduled"])).count()
    selected_count = Application.query.filter(Application.status.in_(["selected", "placed"])).count()
    pending_companies = CompanyProfile.query.filter_by(approval_status="pending").count()
    pending_drives = Drive.query.filter_by(status="pending").count()

    html = f"""
    <html>
      <body style="font-family: Arial, sans-serif;">
        <h2>Monthly Placement Report</h2>
        <p><strong>Generated On:</strong> {datetime.utcnow().strftime("%d-%m-%Y %H:%M UTC")}</p>
        <ul>
          <li>Total drives: {drives_count}</li>
          <li>Total applications: {applications_count}</li>
          <li>Shortlisted or interview scheduled: {shortlisted_count}</li>
          <li>Selected or placed: {selected_count}</li>
          <li>Pending companies: {pending_companies}</li>
          <li>Pending drives: {pending_drives}</li>
        </ul>
      </body>
    </html>
    """

    try:
        msg = Message(subject="Placement Portal Monthly Report", recipients=[admin.email], html=html)
        mail.send(msg)
        return "Monthly report sent"
    except Exception as error:
        print("monthly report error:", error)
        return "Monthly report could not be sent"

@celery.task(bind=True, name="tasks.export_student_applications_csv")
def export_student_applications_csv(self, student_id, email):
    student = StudentProfile.query.get(student_id)
    if not student:
        raise ValueError("Student not found")
    
    applications = Application.query.filter_by(student_id=student.id).order_by(Application.applied_at.desc()).all()
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["Student ID", "Student Name", "Company Name", "Drive(Job title)", "Application Status", "Applied At", "Interview Date", "Feedback"])

    for app in applications:
        writer.writerow([
            student.id,
            student.user.name,
            app.drive.company.user.name if app.drive and app.drive.company else "N/A",
            app.drive.job_title if app.drive else "N/A",
            app.status,
            app.applied_at.strftime("%d-%m-%Y %H:%M") if app.applied_at else "N/A",
            app.interview_datetime.strftime("%d-%m-%Y %H:%M") if app.interview_datetime else "N/A",
            app.feedback or "-"
        ])
    filename = f"applications_{student.id}_{datetime.utcnow().strftime('%Y%m%d%H%M%S')}.csv"
    filepath = os.path.join(current_app.config['EXPORT_FOLDER'], filename)
    with open(filepath, "w", newline="", encoding="utf-8") as file:
        file.write(output.getvalue())

    try: 
        msg = Message(subject="Your CSV export is ready",
                      recipients=[email],
                      body=f"Hello {student.user.name},\n\nYour requested CSV export of applications is ready. Please find the attached file on your dashboard.\n\nBest regards,\nPlacement Portal Team")
        mail.send(msg)
    except Exception as error:
        print("CSV export email error:", error)
    return filename 

celery.conf.timezone = "Asia/Kolkata"
celery.conf.beat_schedule = {
    "daily_reminders" : {
        "task" : "tasks.send_daily_reminders",
        "schedule" : crontab(hour=1, minute=52)
    },
    "monthly_report" : {
        'task' : "tasks.send_monthly_report",
        'schedule' : crontab(hour=1, minute=52, day_of_month=11)
    },
}
        