import hashlib
import re
from datetime import timedelta
from time import time

from flask import Blueprint, current_app, g, jsonify, request
from flask_jwt_extended import create_access_token, current_user, set_access_cookies, unset_jwt_cookies
from sqlalchemy.exc import IntegrityError
from werkzeug.security import check_password_hash, generate_password_hash

from clock import utc_now
from extensions import db, jwt
from models import CompanyProfile, LoginFailure, StudentProfile, User
from routes.helpers import (
    BadInput, account_problem, login_required, read_json, read_number, read_phone, read_text, read_website, save_changes,
)

auth_bp = Blueprint('auth', __name__)

BRANCHES = [
    'Computer Science', 'Information Technology', 'Data Science', 'Electronics and Communication',
    'Electrical', 'Mechanical', 'Civil', 'Chemical',
]
SHORTEST_PASSWORD = 8
TRIES, TRIES_WINDOW = 10, timedelta(minutes=15)
RENEW_AFTER = 24 * 3600

# Checked when nobody has the email, so that a wrong email takes as long as a wrong password.
NOBODY = generate_password_hash('nobody has this password')


@jwt.user_lookup_loader
def find_user(_header, claims):
    user = db.session.get(User, int(claims['sub']))
    if user and user.session_key == claims.get('key'):
        return user
    return None


def session_ended(*_details):
    return jsonify({'message': 'Please log in again.', 'code': 'login_required'}), 401


jwt.user_lookup_error_loader(session_ended)
jwt.expired_token_loader(session_ended)
jwt.invalid_token_loader(session_ended)
jwt.unauthorized_loader(session_ended)


def make_token(user):
    return create_access_token(identity=str(user.id), additional_claims={'role': user.role, 'key': user.session_key})


@auth_bp.after_app_request
def renew_session(response):
    """People who use the portal every day are not logged out in the middle of it."""
    issued = g.get('token_issued')
    if issued and response.status_code < 400 and 'Authorization' not in request.headers:
        if time() - issued > RENEW_AFTER and 'Set-Cookie' not in response.headers:
            set_access_cookies(response, make_token(current_user))
    return response


def read_account(data, name_label):
    email = read_text(data, 'email', 120, 'Email', required=True).lower()
    if not re.fullmatch(r'[^@\s<>,;:"]+@[^@\s<>,;:"]+\.[^@\s<>,;:"]+', email):
        raise BadInput('Email should look like name@example.com')
    password = str(data.get('password') or '')
    check_new_password(password)
    if User.query.filter_by(email=email).first():
        raise BadInput('Email ID already exists.')
    return read_text(data, 'name', 100, name_label, required=True), email, password


def check_new_password(password):
    if not SHORTEST_PASSWORD <= len(password) <= 128:
        raise BadInput(f'Password must have {SHORTEST_PASSWORD} to 128 characters')


def read_student_fields(data):
    return {
        'branch': read_text(data, 'branch', 50, 'Branch', required=True).replace(',', ' '),
        'cgpa': read_number(data, 'cgpa', 0, 10, 'CGPA'),
        'year': read_number(data, 'year', 1, 6, 'Year of study', whole=True),
    }


@auth_bp.route('/register/student', methods=['POST'])
def register_student():
    data = read_json()
    name, email, password = read_account(data, 'Name')
    roll_no = read_text(data, 'roll_no', 20, 'Roll number', required=True).upper()
    fields = read_student_fields(data)
    fields.update(
        phone=read_phone(data, 'phone', 'Phone number'),
        skills=read_text(data, 'skills', 500),
        education=read_text(data, 'education', 1000),
    )
    if StudentProfile.query.filter_by(roll_no=roll_no).first():
        raise BadInput('Roll number already exists.')

    user = User(email=email, role='student', name=name)
    user.set_password(password)
    user.student_profile = StudentProfile(roll_no=roll_no, **fields)
    return save_new_account(user, 'Student registered successfully')


@auth_bp.route('/register/company', methods=['POST'])
def register_company():
    data = read_json()
    name, email, password = read_account(data, 'Company name')
    user = User(email=email, role='company', name=name)
    user.set_password(password)
    user.company_profile = CompanyProfile(
        industry=read_text(data, 'industry', 100),
        location=read_text(data, 'location', 100),
        hr_contact=read_phone(data, 'hr_contact', 'HR contact'),
        website=read_website(data),
        description=read_text(data, 'description', 2000),
    )
    return save_new_account(user, 'Company registered successfully. Wait for admin approval.')


def save_new_account(user, message):
    db.session.add(user)
    try:
        save_changes()
    except IntegrityError:
        # Two people sent the same email or roll number at the same moment.
        db.session.rollback()
        raise BadInput('This email or roll number was registered a moment ago.')
    return jsonify({'message': message}), 201


def signed_in(user):
    token = make_token(user)
    response = jsonify({'token': token, **describe(user)})
    set_access_cookies(response, token)
    return response


def describe(user):
    profile = None
    if user.role == 'student' and user.student_profile:
        profile = user.student_profile.to_dict()
    elif user.role == 'company' and user.company_profile:
        profile = user.company_profile.to_dict()
    return {'user': user.to_dict(), 'profile': profile}


def failure_key(email):
    address = request.headers.get('X-Forwarded-For', request.remote_addr or '').split(',')[0].strip()
    return hashlib.sha256(f'{email}|{address}'.encode()).hexdigest()


@auth_bp.route('/login', methods=['POST'])
def login():
    data = read_json()
    email = str(data.get('email') or '').replace('\x00', '').strip().lower()[:200]
    password = str(data.get('password') or '')[:200]
    if not email or not password:
        raise BadInput('Email and password are required')

    who, since = failure_key(email), utc_now() - TRIES_WINDOW
    if LoginFailure.query.filter(LoginFailure.who == who, LoginFailure.at > since).count() >= TRIES:
        return jsonify({'message': 'Too many wrong tries. Wait 15 minutes and try again.'}), 429

    user = User.query.filter_by(email=email).first()
    if not check_password_hash(user.pass_hash if user else NOBODY, password) or not user:
        LoginFailure.query.filter(LoginFailure.at <= since).delete()
        db.session.add(LoginFailure(who=who))
        db.session.commit()
        return jsonify({'message': 'Invalid email or password'}), 401

    problem = account_problem(user)
    if problem:
        return jsonify({'message': problem[0], 'code': problem[1]}), 403
    LoginFailure.query.filter_by(who=who).delete()
    db.session.commit()
    return signed_in(user)


@auth_bp.route('/demo', methods=['POST'])
def demo_login():
    """One click, no password. Exists only while DEMO is on."""
    role = read_json().get('role')
    user = current_app.config['DEMO'] and User.query.filter_by(role=str(role), is_demo=True).first()
    if not user:
        return jsonify({'message': 'There is no demo account for this.'}), 404
    return signed_in(user)


@auth_bp.route('/logout', methods=['POST'])
def logout():
    response = jsonify({'message': 'Logged out'})
    unset_jwt_cookies(response)
    return response


@auth_bp.route('/password', methods=['PUT'])
@login_required
def change_password():
    if current_user.is_demo:
        raise BadInput('The demo accounts are shared, so their password stays as it is.')
    data = read_json()
    if not current_user.check_password(str(data.get('current_password') or '')):
        raise BadInput('The current password is not right.')
    password = str(data.get('new_password') or '')
    check_new_password(password)
    current_user.set_password(password)
    db.session.commit()
    # Every other session of this person has just ended. This one goes on.
    return signed_in(current_user)


@auth_bp.route('/me', methods=['GET'])
@login_required
def me():
    return jsonify(describe(current_user)), 200


@auth_bp.route('/meta', methods=['GET'])
def meta():
    """What the app needs to know before anybody logs in."""
    return jsonify({'demo': current_app.config['DEMO'], 'branches': BRANCHES})
