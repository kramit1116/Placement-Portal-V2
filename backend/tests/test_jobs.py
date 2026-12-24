from datetime import datetime, timedelta

import pytest

import routes.internal_routes as internal
from app import app
from clock import utc_now
from conftest import Person, new_company, new_drive, new_student, soon
from database import set_up_database
from extensions import db
from models import JobRun, User

CRON = {'Authorization': 'Bearer cron-secret'}


def daily():
    return Person().get('/internal/daily', headers=CRON)


@pytest.fixture
def demo():
    app.config['DEMO'] = True
    with app.app_context():
        db.session.remove()
        db.drop_all()
        set_up_database(app)
    yield
    app.config['DEMO'] = False


def demo_login(role):
    person = Person()
    assert person.post('/auth/demo', {'role': role}).status_code == 200
    return person


def test_only_the_scheduler_may_start_jobs():
    for headers in ({}, {'Authorization': 'Bearer wrong'}, {'Authorization': 'Bearer '}):
        for path in ('/internal/daily', '/internal/reset-demo'):
            assert Person().get(path, headers=headers).status_code == 401
    app.config['CRON_SECRET'] = ''
    try:
        assert Person().get('/internal/daily', headers={'Authorization': 'Bearer '}).status_code == 401
    finally:
        app.config['CRON_SECRET'] = 'cron-secret'


def test_reminders_go_to_the_right_people_once_a_day(admin, monkeypatch):
    monkeypatch.setitem(app.config, 'REPORT_DAY', 32)
    company = new_company(admin, 'Acme')
    asha, ravi = new_student('asha'), new_student('ravi', cgpa=5)
    soon_closing = new_drive(admin, company, job_title='Closing <soon>', min_cgpa=6)
    new_drive(admin, company, job_title='Far away', application_deadline=soon(days=20))
    drive = new_drive(admin, company, job_title='Interviewed')
    ravi.post(f'/student/drives/{drive}/apply')
    card = company.get(f'/company/drives/{drive}/applications').json['applications'][0]
    company.put(f"/company/applications/{card['id']}", {'status': 'interview_scheduled', 'interview_datetime': '2099-01-01T05:30:00Z'})
    company.put(f"/company/applications/{card['id']}", {'interview_datetime': soon(days=1)})

    assert daily().json == {'daily_reminders': 'Wrote reminders to 2 students.'}
    assert daily().json == {'daily_reminders': 'already done today'}
    mails = {item['recipient']: admin.get(f"/admin/mail/{item['id']}").json for item in admin.get('/admin/mail').json['mails']}
    first, second = mails['asha@college.example'], mails['ravi@college.example']
    assert first['status'] == 'held' and 'Closing <soon> at Acme' in first['body'] and 'Far away' not in first['body']
    assert 'Your interviews' in second['body'] and 'Closing' not in second['body']
    assert soon_closing and asha

    # Rejected people are not reminded of the interview they no longer have.
    company.put(f"/company/applications/{card['id']}", {'status': 'rejected'})
    with app.app_context():
        JobRun.query.delete()
        db.session.commit()
    assert daily().json == {'daily_reminders': 'Wrote reminders to 1 students.'}


def test_the_report_goes_out_once_a_month(admin, monkeypatch):
    def on(day):
        monkeypatch.setattr(internal, 'utc_now', lambda: day)
        return daily().json

    monkeypatch.setitem(app.config, 'REPORT_DAY', 3)
    # 18:29 in UTC is one minute before midnight in India.
    assert 'monthly_report' not in on(datetime(2027, 3, 2, 18, 29))
    assert on(datetime(2027, 3, 2, 18, 31))['monthly_report'] == 'Monthly report written'
    assert on(datetime(2027, 3, 9, 4, 0))['monthly_report'] == 'already done today'
    assert on(datetime(2027, 4, 5, 4, 0))['monthly_report'] == 'Monthly report written'
    subject = admin.get('/admin/mail').json['mails'][0]['subject']
    assert subject.startswith('Placement report for')
    assert admin.post('/admin/reports/monthly/send').status_code == 202


def test_a_job_that_fails_is_tried_again(monkeypatch):
    monkeypatch.setitem(app.config, 'REPORT_DAY', 32)

    def broken():
        raise RuntimeError('no')

    monkeypatch.setattr(internal, 'send_daily_reminders', broken)
    assert daily().status_code == 500
    monkeypatch.undo()
    app.config['REPORT_DAY'] = 32
    assert daily().json == {'daily_reminders': 'Wrote reminders to 0 students.'}


def test_real_mail_is_sent_when_it_is_set_up(admin, monkeypatch):
    from extensions import mail
    monkeypatch.setitem(app.config, 'MAIL_LIVE', True)
    sent = []
    monkeypatch.setattr(mail, 'send', sent.append)
    admin.post('/admin/reports/monthly/send')
    assert sent[0].recipients == ['admin@college.example']
    assert admin.get('/admin/mail').json['mails'][0]['status'] == 'sent'

    def refuse(_message):
        raise OSError('no server')

    monkeypatch.setattr(mail, 'send', refuse)
    admin.post('/admin/reports/monthly/send')
    assert admin.get('/admin/mail').json['mails'][0]['status'] == 'failed'


def test_there_is_no_demo_unless_it_is_switched_on():
    assert Person().post('/auth/demo', {'role': 'admin'}).status_code == 404
    assert Person().get('/internal/reset-demo', headers=CRON).status_code == 404
    assert Person().get('/auth/meta').json['demo'] is False


def test_the_demo_for_each_role(demo):
    assert Person().get('/auth/meta').json['demo'] is True
    student, company, admin = demo_login('student'), demo_login('company'), demo_login('admin')
    home = student.get('/student/dashboard').json
    assert home['agenda'] and home['applications'] and home['placements']
    assert student.get(f"/resumes/{home['profile']['id']}").data.startswith(b'%PDF')
    drives = company.get('/company/dashboard').json['drives']
    board = company.get(f"/company/drives/{drives[-1]['id']}/applications").json['applications']
    assert len({card['status'] for card in board}) >= 5
    assert admin.get('/admin/dashboard').json['waiting']['companies']
    mails = admin.get('/admin/mail').json['mails']
    assert mails and all(item['status'] == 'held' and item['recipient'].endswith('.example') for item in mails)
    for drive in student.get('/student/drives').json:
        assert drive['application_deadline'] > soon(days=0)


def test_demo_accounts_stay_usable_for_the_next_visitor(demo):
    student, company, admin = demo_login('student'), demo_login('company'), demo_login('admin')
    ids = {item['name']: item['id'] for item in admin.get('/admin/students').json + admin.get('/admin/companies').json if item['is_demo']}
    assert admin.post(f"/admin/students/{ids['Ananya Iyer']}/action", {'action': 'blacklist'}).status_code == 400
    assert admin.post(f"/admin/companies/{ids['Kaveri Systems']}/action", {'action': 'reject'}).status_code == 400
    for person in (student, company, admin):
        assert person.put('/auth/password', {'current_password': 'x', 'new_password': 'password-2'}).status_code == 400
    assert student.put('/student/profile', {'name': 'Somebody'}).status_code == 400
    assert company.put('/company/profile', {'name': 'Something'}).status_code == 400
    assert student.put('/student/profile', {'skills': 'Rust'}).status_code == 200


def test_the_demo_is_new_every_night(demo):
    visitor = new_student('visitor')
    student = demo_login('student')
    student.put('/student/profile', {'skills': 'Nonsense'})
    first = daily().json
    assert first == {'reset_demo': 'The demo has fresh sample data.'}
    assert daily().json == {'reset_demo': 'already done today'}
    assert visitor.get('/student/profile').status_code == 401
    assert demo_login('student').get('/student/profile').json['skills'] != 'Nonsense'
    assert Person().login('admin@college.example', 'admin-secret').get('/admin/dashboard').status_code == 200
    # An old session never turns into a session of somebody who got the same number.
    assert student.get('/auth/me').status_code == 401
    assert Person().get('/internal/reset-demo', headers=CRON).status_code == 200


def test_the_demo_never_deletes_real_accounts(student):
    from demo import reset_demo
    with app.app_context():
        assert 'leaves it alone' in reset_demo()
        assert User.query.filter_by(email='asha@college.example').count() == 1
    assert utc_now() - timedelta(days=1) < utc_now()
