"""api.yaml and vercel.json describe the same portal as the code."""
import json
import re
from pathlib import Path

import yaml

from app import SECURITY_HEADERS, app
from conftest import new_drive
from extensions import db
from models import Application, CompanyProfile, Drive, OutboxMail, StudentProfile, User

ROOT = Path(__file__).parent.parent.parent
API = yaml.safe_load((ROOT / 'api.yaml').read_text())


def test_every_address_is_described():
    in_code = {
        (re.sub(r'<(?:\w+:)?(\w+)>', r'{\1}', rule.rule).removeprefix('/api'), method.lower())
        for rule in app.url_map.iter_rules() if rule.rule.startswith('/api/')
        for method in rule.methods - {'HEAD', 'OPTIONS'}
    }
    described = {(path, method) for path, methods in API['paths'].items() for method in methods}
    assert in_code == described


def test_every_field_is_described(admin, company, student):
    drive = new_drive(admin, company)
    student.post(f'/student/drives/{drive}/apply')
    student.post('/student/export/applications')
    schemas = API['components']['schemas']
    with app.app_context():
        for name, model in {'User': User, 'StudentProfile': StudentProfile, 'CompanyProfile': CompanyProfile,
                            'Drive': Drive, 'Application': Application, 'Mail': OutboxMail}.items():
            record = db.session.query(model).first()
            assert set(record.to_dict()) == set(schemas[name]['properties']), name


def test_vercel_sends_the_same_headers():
    settings = json.loads((ROOT / 'vercel.json').read_text())
    assert {item['key']: item['value'] for item in settings['headers'][0]['headers']} == SECURITY_HEADERS
    assert [job['path'] for job in settings['crons']] == ['/api/internal/daily']
