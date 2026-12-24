"""The API, used the way the app uses it. Runs on SQLite, or on the empty database in TEST_DATABASE_URL."""
import os
import sys
import tempfile
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent))
os.environ['DATABASE_URL'] = os.getenv('TEST_DATABASE_URL') or f'sqlite:///{tempfile.mkdtemp()}/test.db'
os.environ.setdefault('REDIS_URL', '')
os.environ.update(ADMIN_PASSWORD='admin-secret', ADMIN_EMAIL='admin@college.example', CRON_SECRET='cron-secret',
                  MAIL_USERNAME='', MAIL_PASSWORD='', DEMO='0')

from app import app  # noqa: E402
from clock import iso, utc_now  # noqa: E402
from database import set_up_database  # noqa: E402
from extensions import cache, db  # noqa: E402

PDF = b'%PDF-1.4\n% a small file\n%%EOF'


class Person:
    """A browser: it keeps cookies and sends the CSRF token back, like services/api.js does."""

    def __init__(self):
        self.client = app.test_client()

    def send(self, method, path, **kwargs):
        token = self.client.get_cookie('csrf_access_token')
        headers = {'X-CSRF-TOKEN': token.value} if token else {}
        return self.client.open('/api' + path, method=method, headers={**headers, **kwargs.pop('headers', {})}, **kwargs)

    def get(self, path, **kwargs):
        return self.send('GET', path, **kwargs)

    def post(self, path, json=None, **kwargs):
        return self.send('POST', path, **({'json': json or {}} if 'data' not in kwargs else {}), **kwargs)

    def put(self, path, json):
        return self.send('PUT', path, json=json)

    def login(self, email, password='password-1'):
        answer = self.post('/auth/login', {'email': email, 'password': password})
        assert answer.status_code == 200, answer.json
        return self


def soon(**delta):
    from datetime import timedelta
    return iso(utc_now() + timedelta(**(delta or {'days': 5})))


@pytest.fixture(autouse=True)
def empty_database():
    with app.app_context():
        db.session.remove()
        db.drop_all()
        set_up_database(app)
        cache.clear()
    yield
    with app.app_context():
        db.session.remove()
        db.drop_all()


@pytest.fixture
def admin():
    return Person().login('admin@college.example', 'admin-secret')


@pytest.fixture
def student():
    return new_student('asha')


@pytest.fixture
def company(admin):
    return new_company(admin, 'Acme')


def new_student(name, /, **fields):
    person = Person()
    answer = person.post('/auth/register/student', {
        'name': name.title(), 'email': f'{name}@college.example', 'password': 'password-1', 'roll_no': f'22f1{name}',
        'branch': 'Computer Science', 'cgpa': 8.5, 'year': 4, **fields})
    assert answer.status_code == 201, answer.json
    person.login(f'{name}@college.example')
    person.id = person.get('/student/profile').json['id']
    return person


def new_company(admin, name):
    person = Person()
    email = f'hr@{name.lower()}.example'
    assert person.post('/auth/register/company', {'name': name, 'email': email, 'password': 'password-1'}).status_code == 201
    person.id = next(item['id'] for item in admin.get('/admin/companies').json if item['name'] == name)
    assert admin.post(f'/admin/companies/{person.id}/action', {'action': 'approve'}).status_code == 200
    person.email = email
    return person.login(email)


def new_drive(admin, company, approve=True, **fields):
    answer = company.post('/company/drives', {
        'job_title': 'Engineer', 'job_description': 'Build things', 'application_deadline': soon(), 'salary': '10 LPA', **fields})
    assert answer.status_code == 201, answer.json
    drive_id = answer.json['drive']['id']
    if approve:
        assert admin.post(f'/admin/drives/{drive_id}/action', {'action': 'approve'}).status_code == 200
    return drive_id
