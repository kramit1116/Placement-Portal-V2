import io

from flask import Blueprint, jsonify, send_file
from flask_jwt_extended import current_user

from extensions import db
from models import Application, Drive, ResumeFile, StudentProfile
from routes.helpers import login_required

file_bp = Blueprint('files', __name__)

TYPES = {
    'pdf': 'application/pdf',
    'doc': 'application/msword',
    'docx': 'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
}


def may_read_resume(user, student):
    """The student, the placement office, and companies this student has applied to. Nobody else."""
    if user.role == 'admin':
        return True
    if user.role == 'student':
        return student.user_id == user.id
    return db.session.query(Application.id).join(Drive, Drive.id == Application.drive_id).filter(
        Application.student_id == student.id, Drive.company_id == user.company_profile.id).first() is not None


@file_bp.route('/resumes/<int:student_id>', methods=['GET'])
@login_required
def get_resume(student_id):
    student = db.session.get(StudentProfile, student_id)
    if not student or not may_read_resume(current_user, student):
        return jsonify({'message': 'There is no resume here that you may open.'}), 404
    record = db.session.get(ResumeFile, student_id)
    if not record:
        return jsonify({'message': 'This student has not uploaded a resume yet.'}), 404
    # A PDF opens in the browser. Word files are downloaded.
    return send_file(io.BytesIO(record.data), mimetype=TYPES.get(record.kind, 'application/octet-stream'),
                     as_attachment=record.kind != 'pdf', download_name=student.resume_filename)
