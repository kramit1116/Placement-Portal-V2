import secrets

from sqlalchemy import UniqueConstraint
from werkzeug.security import generate_password_hash, check_password_hash

from clock import iso, utc_now
from extensions import db

# How far a student has come with one drive, in order. 'rejected' is outside the line.
STAGES = ['applied', 'shortlisted', 'interview_scheduled', 'selected', 'placed']
APPLICATION_STATUSES = STAGES + ['rejected']


def new_session_key():
    return secrets.token_hex(8)


def join(name):
    """The other side is always there and always shown, so it is read in the same query."""
    return db.backref(name, lazy='joined', innerjoin=True)


class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    pass_hash = db.Column(db.String(256), nullable=False)
    role = db.Column(db.String(20), nullable=False)  # 'admin', 'student', 'company'
    is_active = db.Column(db.Boolean, default=True)
    is_demo = db.Column(db.Boolean, default=False)  # one of the shared one-click accounts
    session_key = db.Column(db.String(16), default=new_session_key)  # a new key ends every session of this person

    student_profile = db.relationship('StudentProfile', backref=join('user'), uselist=False)
    company_profile = db.relationship('CompanyProfile', backref=join('user'), uselist=False)

    def set_password(self, password):
        self.pass_hash = generate_password_hash(password)
        self.session_key = new_session_key()

    def check_password(self, password):
        return check_password_hash(self.pass_hash, password)

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'email': self.email,
            'role': self.role,
            'is_active': self.is_active,
            'is_demo': bool(self.is_demo)
        }


class StudentProfile(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    roll_no = db.Column(db.String(20), unique=True, nullable=False)
    branch = db.Column(db.String(50), nullable=False)
    year = db.Column(db.Integer, nullable=False)
    cgpa = db.Column(db.Float, nullable=False)
    phone = db.Column(db.String(15), nullable=True)
    skills = db.Column(db.String(500), nullable=True)
    education = db.Column(db.Text, nullable=True)
    resume_filename = db.Column(db.String(256), nullable=True)

    applications = db.relationship('Application', backref=join('student'), lazy=True)
    placements = db.relationship('Placement', backref=join('student'), lazy=True)
    resume = db.relationship('ResumeFile', uselist=False, cascade='all, delete-orphan')

    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'name': self.user.name,
            'email': self.user.email,
            'is_active': self.user.is_active,
            'is_demo': bool(self.user.is_demo),
            'roll_no': self.roll_no,
            'branch': self.branch,
            'year': self.year,
            'cgpa': self.cgpa,
            'phone': self.phone,
            'skills': self.skills,
            'education': self.education,
            'resume_filename': self.resume_filename
        }


class ResumeFile(db.Model):
    """The file itself, away from the profile so that lists do not read it."""
    student_id = db.Column(db.Integer, db.ForeignKey('student_profile.id'), primary_key=True)
    kind = db.Column(db.String(4), nullable=False)  # 'pdf', 'doc', 'docx'
    data = db.Column(db.LargeBinary, nullable=False)
    uploaded_at = db.Column(db.DateTime, default=utc_now)


class CompanyProfile(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    industry = db.Column(db.String(100))
    location = db.Column(db.String(100))
    hr_contact = db.Column(db.String(15))
    description = db.Column(db.Text, nullable=True)
    website = db.Column(db.String(200), nullable=True)
    approval_status = db.Column(db.String(20), default='pending') # 'pending', 'approved', 'rejected'

    drives = db.relationship('Drive', backref=join('company'), lazy=True)
    placements = db.relationship('Placement', backref=join('company'), lazy=True)

    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'name': self.user.name,
            'email': self.user.email,
            'is_active': self.user.is_active,
            'is_demo': bool(self.user.is_demo),
            'industry': self.industry,
            'location': self.location,
            'hr_contact': self.hr_contact,
            'description': self.description,
            'website': self.website,
            'approval_status': self.approval_status
        }


class Drive(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    company_id = db.Column(db.Integer, db.ForeignKey('company_profile.id'), nullable=False, index=True)
    job_title = db.Column(db.String(100), nullable=False)
    job_description = db.Column(db.Text, nullable=False)
    required_skills = db.Column(db.String(500), nullable=True)
    min_cgpa = db.Column(db.Float, default=0.0)
    eligible_branches = db.Column(db.String(200), default='all')
    salary = db.Column(db.String(50), nullable=True)
    application_deadline = db.Column(db.DateTime, nullable=False)
    status = db.Column(db.String(20), default='pending') # 'pending', 'approved', 'rejected', 'closed', cancelled
    status_before_cancel = db.Column(db.String(20), nullable=True)  # what to go back to when a company returns
    eligible_year = db.Column(db.Integer, default=0)  # the lowest year of study that may apply, 0 for any
    created_at = db.Column(db.DateTime, default=utc_now)

    applications = db.relationship('Application', backref=join('drive'), lazy=True)
    placements = db.relationship('Placement', backref=join('drive'), lazy=True)

    def cancel(self):
        if self.status != 'cancelled':
            self.status_before_cancel = self.status
            self.status = 'cancelled'

    def restore(self):
        if self.status == 'cancelled':
            self.status = self.status_before_cancel or 'pending'
            self.status_before_cancel = None

    def to_dict(self):
        return {
            'id': self.id,
            'company_id': self.company_id,
            'company_name': self.company.user.name,
            'company_location': self.company.location,
            'company_industry': self.company.industry,
            'company_website': self.company.website,
            'company_description': self.company.description,
            'job_title': self.job_title,
            'job_description': self.job_description,
            'required_skills': self.required_skills,
            'min_cgpa': self.min_cgpa,
            'eligible_branches': self.eligible_branches,
            'salary': self.salary,
            'application_deadline': iso(self.application_deadline),
            'deadline_passed': self.application_deadline < utc_now(),
            'status': self.status,
            'eligible_year': self.eligible_year,
            'created_at': iso(self.created_at),
            'applicant_count': self.applicant_count
        }


class Application(db.Model):
    __table_args__ = (UniqueConstraint('student_id', 'drive_id', name='unique_application'),)

    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('student_profile.id'), nullable=False)
    drive_id = db.Column(db.Integer, db.ForeignKey('drive.id'), nullable=False, index=True)
    applied_at = db.Column(db.DateTime, default=utc_now)
    status = db.Column(db.String(20), default='applied') # one of APPLICATION_STATUSES
    interview_datetime = db.Column(db.DateTime, nullable=True)
    feedback = db.Column(db.Text, nullable=True)
    updated_at = db.Column(db.DateTime, default=utc_now, onupdate=utc_now)

    def to_dict(self):
        return {
            'id': self.id,
            'student_id': self.student_id,
            'student_name': self.student.user.name,
            'drive_id': self.drive_id,
            'roll_no': self.student.roll_no,
            'student_branch': self.student.branch,
            'student_email': self.student.user.email,
            'company_name': self.drive.company.user.name,
            'job_title': self.drive.job_title,
            'salary': self.drive.salary,
            'drive_status': self.drive.status,
            'applied_at': iso(self.applied_at),
            'status': self.status,
            'interview_datetime': iso(self.interview_datetime),
            'feedback': self.feedback,
            'updated_at': iso(self.updated_at)
        }

    def to_company_dict(self):
        """What the company sees on its board, and the admin in the list: the person as well as the application."""
        return {
            **self.to_dict(),
            'student_year': self.student.year,
            'student_cgpa': self.student.cgpa,
            'student_phone': self.student.phone,
            'student_skills': self.student.skills,
            'student_education': self.student.education,
            'student_is_active': self.student.user.is_active,
            'resume_filename': self.student.resume_filename
        }


# Counted by the database, in the same query as the drive.
Drive.applicant_count = db.column_property(
    db.select(db.func.count(Application.id))
    .where(Application.drive_id == Drive.id)
    .correlate_except(Application)
    .scalar_subquery()
)


class Placement(db.Model):
    __table_args__ = (UniqueConstraint('student_id', 'drive_id', name='unique_placement'),)

    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('student_profile.id'), nullable=False)
    company_id = db.Column(db.Integer, db.ForeignKey('company_profile.id'), nullable=False)
    drive_id = db.Column(db.Integer, db.ForeignKey('drive.id'), nullable=False)
    job_title = db.Column(db.String(100), nullable=False)
    salary = db.Column(db.String(50), nullable=True)
    joining_date = db.Column(db.DateTime, nullable=True)
    created_at = db.Column(db.DateTime, default=utc_now)

    def to_dict(self):
        return {
            'id': self.id,
            'student_id': self.student_id,
            'student_name': self.student.user.name,
            'company_id': self.company_id,
            'company_name': self.company.user.name,
            'drive_id': self.drive_id,
            'job_title': self.job_title,
            'salary': self.salary,
            'joining_date': self.joining_date.strftime('%Y-%m-%d') if self.joining_date else None,
            'created_at': iso(self.created_at)
        }


class Export(db.Model):
    """A CSV somebody asked for. It waits here for its owner, so that any copy of the app can hand it over."""
    id = db.Column(db.String(32), primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('student_profile.id'), nullable=False, index=True)
    status = db.Column(db.String(10), default='pending', nullable=False)  # 'pending', 'done', 'failed'
    filename = db.Column(db.String(100), nullable=True)
    data = db.Column(db.LargeBinary, nullable=True)
    created_at = db.Column(db.DateTime, default=utc_now, nullable=False)


class OutboxMail(db.Model):
    """Every mail the portal writes, sent or not."""
    id = db.Column(db.Integer, primary_key=True)
    recipient = db.Column(db.String(120), nullable=False)
    subject = db.Column(db.String(200), nullable=False)
    body = db.Column(db.Text, nullable=True)
    html = db.Column(db.Text, nullable=True)
    status = db.Column(db.String(10), default='held', nullable=False)  # 'held', 'sent', 'failed'
    created_at = db.Column(db.DateTime, default=utc_now, nullable=False)

    def to_dict(self):
        return {
            'id': self.id,
            'recipient': self.recipient,
            'subject': self.subject,
            'status': self.status,
            'created_at': iso(self.created_at)
        }


class JobRun(db.Model):
    """A scheduled job that has run on a day. The host may call twice, and the second call must do nothing."""
    name = db.Column(db.String(50), primary_key=True)
    day = db.Column(db.String(10), primary_key=True)
    ran_at = db.Column(db.DateTime, default=utc_now, nullable=False)


class LoginFailure(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    who = db.Column(db.String(64), nullable=False, index=True)  # a hash of the email and the address it came from
    at = db.Column(db.DateTime, default=utc_now, nullable=False)


class AppState(db.Model):
    """Small facts all copies of the app share: the version of the data, and the shape of the tables."""
    name = db.Column(db.String(20), primary_key=True)
    number = db.Column(db.Integer, default=0, nullable=False)
    text = db.Column(db.String(64), default='', nullable=False)
