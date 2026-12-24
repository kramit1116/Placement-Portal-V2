import re
from datetime import datetime
from functools import wraps

from flask import current_app, g, jsonify, request
from flask_jwt_extended import current_user, get_jwt, verify_jwt_in_request

from clock import make_naive_utc, utc_now
from extensions import cache, db
from models import AppState, CompanyProfile, Drive, User


class BadInput(Exception):
    """Something the person typed is not usable. The message is shown to them as it is."""


def get_current_user():
    return current_user


def account_problem(user):
    """Why this person may not use the portal right now, or None. Checked on every request, so it works at once."""
    if not user.is_active:
        return 'Your account has been blacklisted. Contact the placement office.', 'blacklisted'
    if user.role == 'company':
        status = user.company_profile.approval_status if user.company_profile else 'missing'
        if status == 'pending':
            return 'Your company is waiting for approval by the placement office.', 'pending'
        if status != 'approved':
            return 'Your company was not approved. Contact the placement office.', 'rejected'
    return None


def login_required(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        verify_jwt_in_request()
        problem = account_problem(current_user)
        if problem:
            return jsonify({'message': problem[0], 'code': problem[1]}), 403
        g.token_issued = get_jwt()['iat']
        return func(*args, **kwargs)
    return wrapper


def role_required(required_role):
    def decorator(func):
        @wraps(func)
        @login_required
        def wrapper(*args, **kwargs):
            if current_user.role != required_role:
                return jsonify({'message': 'This page belongs to another kind of account.', 'code': 'wrong_role'}), 403
            return func(*args, **kwargs)
        return wrapper
    return decorator


def admin_required(func):
    return role_required('admin')(func)


def student_required(func):
    return role_required('student')(func)


def company_required(func):
    return role_required('company')(func)


def read_json():
    data = request.get_json()
    if not isinstance(data, dict):
        raise BadInput('Send a JSON object.')
    return data


def read_text(data, field, limit, label=None, required=False):
    label = label or field.replace('_', ' ').capitalize()
    value = data.get(field)
    value = '' if value is None else str(value).replace('\x00', '').strip()
    if required and not value:
        raise BadInput(f'{label} is required')
    if len(value) > limit:
        raise BadInput(f'{label} can have at most {limit} characters')
    return value


def read_number(data, field, lowest, highest, label, default=None, whole=False):
    value = data.get(field)
    if value is None or value == '':
        if default is None:
            raise BadInput(f'{label} is required')
        return default
    try:
        number = int(value) if whole else float(value)
    except (TypeError, ValueError, OverflowError):
        raise BadInput(f'{label} must be a {"whole " if whole else ""}number')
    # Written this way round so that "nan" is refused as well.
    if not lowest <= number <= highest:
        raise BadInput(f'{label} must be between {lowest} and {highest}')
    return number


def read_phone(data, field, label):
    phone = read_text(data, field, 15, label)
    if phone and not re.fullmatch(r'\+?[0-9 ()-]{6,15}', phone):
        raise BadInput(f'{label} should be a phone number, such as 98765 43210')
    return phone


def read_website(data, field='website'):
    website = read_text(data, field, 190, 'Website')
    if website and not re.match(r'https?://', website, re.IGNORECASE):
        website = f'https://{website}'
    if website and not re.fullmatch(r'https?://[\w.-]+\.\w{2,}(:\d+)?([/?#][^\s"<>]*)?', website, re.IGNORECASE):
        raise BadInput('Website should look like https://example.com')
    return website


def parse_iso_datetime(value):
    parsed = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
    return make_naive_utc(parsed)


def read_time(data, field, label):
    if not data.get(field):
        return None
    try:
        return parse_iso_datetime(data[field])
    except (ValueError, OverflowError):
        raise BadInput(f'{label} must be a date and time')


def read_search(name='search'):
    return request.args.get(name, '').replace('\x00', '').strip()[:100]


def save_changes():
    """Commit, and in the same step move the data version on, so every copy of the app drops its cached answers."""
    db.session.flush()
    db.session.execute(db.update(AppState).where(AppState.name == 'data').values(number=AppState.number + 1))
    db.session.commit()


def ask_cache(method, *args, **kwargs):
    # A cache that is down only makes things slower.
    try:
        return method(*args, **kwargs)
    except Exception as error:
        current_app.logger.warning('The cache does not answer: %s', error)
        return None


def cached_answer(name, build, timeout=None):
    """The answer from the cache, if nothing in the database has changed since it was made."""
    state = db.session.execute(db.select(AppState.text, AppState.number).where(AppState.name == 'data')).one()
    key = f'{name}:{state.text}:{state.number}'
    answer = ask_cache(cache.get, key)
    if answer is None:
        answer = build()
        ask_cache(cache.set, key, answer, timeout=timeout)
    return answer


def check_drive_eligibility(student, drive):
    if drive.min_cgpa and student.cgpa < drive.min_cgpa:
        return False, f"Needs a CGPA of {drive.min_cgpa:g}, yours is {student.cgpa:g}"
    if drive.eligible_year and student.year < drive.eligible_year:
        return False, f"Open from year {drive.eligible_year}, you are in year {student.year}"

    if drive.eligible_branches and drive.eligible_branches.lower() != 'all':
        allowed = [item.strip() for item in drive.eligible_branches.split(',') if item.strip()]
        if student.branch.lower() not in [item.lower() for item in allowed]:
            return False, f"Only for {', '.join(allowed)}"

    return True, "Eligible to apply"


def open_drives():
    """Drives a student can apply to today."""
    return (
        Drive.query.join(Drive.company).join(CompanyProfile.user)
        .filter(Drive.status == 'approved', Drive.application_deadline >= utc_now(),
                CompanyProfile.approval_status == 'approved', User.is_active.is_(True))
        .order_by(Drive.application_deadline.asc(), Drive.id)
    )
