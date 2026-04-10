from datetime import datetime 
from sqlalchemy import UniqueConstraint
from werkzeug.security import generate_password_hash, check_password_hash  
from extensions import db  

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    pass_hash = db.Column(db.String(256), nullable=False)
    role = db.Column(db.String(20), nullable=False)  # 'admin', 'student', 'company'
    is_active = db.Column(db.Boolean, default=True)

    student_profile = db.relationship('StudentProfile',backref='user', uselist=False)
    company_profile = db.relationship('CompanyProfile', backref='user', uselist=False)

    def set_password(self, password):
        self.pass_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.pass_hash, password)
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'email': self.email,
            'role': self.role,
            'is_active': self.is_active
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

    applications = db.relationship('Application', backref='student', lazy=True)
    placements = db.relationship('Placement', backref='student', lazy=True)

    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'name': self.user.name,
            'email': self.user.email,
            'is_active': self.user.is_active,
            'roll_no': self.roll_no,
            'branch': self.branch,
            'year': self.year,
            'cgpa': self.cgpa,
            'phone': self.phone,
            'skills': self.skills,
            'education': self.education,
            'resume_filename': self.resume_filename
        }

class CompanyProfile(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    industry = db.Column(db.String(100))
    location = db.Column(db.String(100))
    hr_contact = db.Column(db.String(15))
    description = db.Column(db.Text, nullable=True)
    website = db.Column(db.String(200), nullable=True)
    approval_status = db.Column(db.String(20), default='pending') # 'pending', 'approved', 'rejected'

    drives = db.relationship('Drive', backref='company', lazy=True)
    placements = db.relationship('Placement', backref='company', lazy=True)

    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'name': self.user.name,
            'email': self.user.email,
            'is_active': self.user.is_active,
            'industry': self.industry,
            'location': self.location,
            'hr_contact': self.hr_contact,
            'description': self.description,
            'website': self.website,
            'approval_status': self.approval_status
        }
    
class Drive(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    company_id = db.Column(db.Integer, db.ForeignKey('company_profile.id'), nullable=False)
    job_title = db.Column(db.String(100), nullable=False)
    job_description = db.Column(db.Text, nullable=False)
    required_skills = db.Column(db.String(500), nullable=True)
    min_cgpa = db.Column(db.Float, default=0.0)
    eligible_branches = db.Column(db.String(200), default='all')
    salary = db.Column(db.String(50), nullable=True)
    application_deadline = db.Column(db.DateTime, nullable=False)
    status = db.Column(db.String(20), default='pending') # 'pending', 'approved', 'rejected', 'closed', cancelled
    eligible_year = db.Column(db.Integer, default=0) 
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    applications = db.relationship('Application', backref='drive', lazy=True)
    placements = db.relationship('Placement', backref='drive', lazy=True)

    def to_dict(self):
        return {
            'id': self.id,
            'company_id': self.company_id,
            'company_name': self.company.user.name,
            'job_title': self.job_title,
            'job_description': self.job_description,
            'required_skills': self.required_skills,
            'min_cgpa': self.min_cgpa,
            'eligible_branches': self.eligible_branches,
            'salary': self.salary,
            'application_deadline': self.application_deadline.isoformat(),
            'status': self.status,
            'eligible_year': self.eligible_year,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'applicant_count':len(self.applications)
        }
    
class Application(db.Model):
    __table_args__ = (UniqueConstraint('student_id', 'drive_id', name='unique_application'),)

    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('student_profile.id'), nullable=False)
    drive_id = db.Column(db.Integer, db.ForeignKey('drive.id'), nullable=False)
    applied_at = db.Column(db.DateTime, default=datetime.utcnow)
    status = db.Column(db.String(20), default='applied') # (Applied / Shortlisted / Interview / Offer / Rejected / Placed)
    interview_datetime = db.Column(db.DateTime, nullable=True)
    feedback = db.Column(db.Text, nullable=True)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'student_id': self.student_id,
            'student_name': self.student.user.name,
            'drive_id': self.drive_id,
            'roll_no': self.student.roll_no if self.student else None,
            'student_branch': self.student.branch if self.student else None,
            'student_email': self.student.user.email if self.student else None,
            'company_name': self.drive.company.user.name,
            'job_title': self.drive.job_title,
            'applied_at': self.applied_at.isoformat(),
            'status': self.status,
            'interview_datetime': self.interview_datetime.isoformat() if self.interview_datetime else None,
            'feedback': self.feedback,
            'updated_at': self.updated_at.isoformat()
        }
    
class Placement(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('student_profile.id'), nullable=False)
    company_id = db.Column(db.Integer, db.ForeignKey('company_profile.id'), nullable=False)
    drive_id = db.Column(db.Integer, db.ForeignKey('drive.id'), nullable=False)
    job_title = db.Column(db.String(100), nullable=False)
    salary = db.Column(db.String(50), nullable=True)
    joining_date = db.Column(db.DateTime, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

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
            'joining_date': self.joining_date.isoformat() if self.joining_date else None,
            'created_at': self.created_at.isoformat()
        }
    
def create_admin():
    admin = User.query.filter_by(role='admin').first()
    if admin:
        return admin
    
    admin = User(name='Admin', email='kramit1116@gmail.com', role='admin')
    admin.set_password('123')
    db.session.add(admin)
    db.session.commit()
    return admin