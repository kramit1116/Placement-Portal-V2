import csv
import io
from datetime import timedelta
from threading import Barrier, Thread

import pytest

from app import app
from clock import utc_now
from conftest import PDF, Person, new_company, new_drive, new_student, soon
from extensions import db
from models import Application, Drive, Placement, User


def test_a_whole_season(admin, company, student):
    drive = new_drive(admin, company, approve=False)
    assert student.get('/student/drives').json == []
    admin.post(f'/admin/drives/{drive}/action', {'action': 'approve'})
    assert [item['id'] for item in student.get('/student/drives').json] == [drive]

    assert student.post(f'/student/drives/{drive}/apply').status_code == 201
    listed = student.get('/student/drives').json[0]
    assert listed['already_applied'] and listed['applicant_count'] == 1

    board = company.get(f'/company/drives/{drive}/applications').json
    card = board['applications'][0]
    assert card['student_name'] == 'Asha' and card['student_cgpa'] == 8.5

    move = f"/company/applications/{card['id']}"
    assert company.put(move, {'status': 'shortlisted'}).status_code == 200
    assert student.get('/student/applications').json[0]['status'] == 'shortlisted'

    assert 'date and time' in company.put(move, {'status': 'interview_scheduled'}).json['message']
    assert 'future' in company.put(move, {'status': 'interview_scheduled', 'interview_datetime': soon(days=-1)}).json['message']
    at = soon(days=2)
    assert company.put(move, {'status': 'interview_scheduled', 'interview_datetime': at}).status_code == 200
    home = student.get('/student/dashboard').json
    assert home['agenda'][0]['kind'] == 'interview' and home['agenda'][0]['at'] == at
    assert company.get('/company/dashboard').json['interviews'][0]['student_name'] == 'Asha'

    placed = company.put(move, {'status': 'placed', 'salary': '12 LPA', 'joining_date': '2027-07-01'}).json['application']
    assert placed['placement']['salary'] == '12 LPA' and placed['placement']['joining_date'] == '2027-07-01'
    record = student.get('/student/placements').json[0]
    letter = student.client.get(record['confirmation_url'])
    assert 'Asha' in letter.text and '01 Jul 2027' in letter.text and '12 LPA' in letter.text
    assert admin.get('/admin/dashboard').json['placed_students'] == 1

    # Editing a placement keeps one record, and taking it back removes it.
    company.put(move, {'status': 'placed', 'salary': '13 LPA'})
    assert [item['salary'] for item in student.get('/student/placements').json] == ['13 LPA']
    company.put(move, {'status': 'selected'})
    assert student.get('/student/placements').json == []


def test_times_say_that_they_are_utc(admin, company):
    new_drive(admin, company)
    assert company.get('/company/drives').json[0]['application_deadline'].endswith('Z')


def test_login_does_not_say_who_exists(student):
    wrong = Person().post('/auth/login', {'email': 'asha@college.example', 'password': 'wrong'})
    nobody = Person().post('/auth/login', {'email': 'nobody@college.example', 'password': 'wrong'})
    assert (wrong.status_code, wrong.json) == (nobody.status_code, nobody.json) == (401, {'message': 'Invalid email or password'})


def test_guessing_passwords_is_stopped(student):
    guesser = Person()
    for _ in range(10):
        assert guesser.post('/auth/login', {'email': 'asha@college.example', 'password': 'wrong'}).status_code == 401
    assert guesser.post('/auth/login', {'email': 'asha@college.example', 'password': 'password-1'}).status_code == 429


def test_the_token_is_out_of_reach_of_scripts_and_changes_need_a_second_token(student):
    answer = Person().post('/auth/login', {'email': 'asha@college.example', 'password': 'password-1'})
    access, csrf = sorted(answer.headers.getlist('Set-Cookie'))
    assert 'HttpOnly' in access and 'SameSite=Lax' in access and 'HttpOnly' not in csrf
    assert student.client.put('/api/student/profile', json={'phone': '9876543210'}).status_code == 401
    assert student.put('/student/profile', {'phone': '9876543210'}).status_code == 200


def test_the_token_also_works_as_a_header(student):
    token = Person().post('/auth/login', {'email': 'asha@college.example', 'password': 'password-1'}).json['token']
    fresh = app.test_client()
    assert fresh.get('/api/auth/me').status_code == 401
    assert fresh.get('/api/auth/me', headers={'Authorization': f'Bearer {token}'}).json['user']['name'] == 'Asha'


def test_a_new_password_ends_the_other_sessions(student):
    phone = Person().login('asha@college.example')
    assert student.send('PUT', '/auth/password', json={'current_password': 'x', 'new_password': 'password-2'}).status_code == 400
    assert student.put('/auth/password', {'current_password': 'password-1', 'new_password': 'password-2'}).status_code == 200
    assert student.get('/student/profile').status_code == 200
    assert phone.get('/student/profile').status_code == 401


def test_blacklisting_works_at_once(admin, company, student):
    drive = new_drive(admin, company)
    student.post(f'/student/drives/{drive}/apply')
    admin.post(f'/admin/students/{student.id}/action', {'action': 'blacklist'})
    for path in ('/student/dashboard', '/auth/me'):
        assert student.get(path).status_code == 403
    assert student.get(path).json['code'] == 'blacklisted'
    assert Person().post('/auth/login', {'email': 'asha@college.example', 'password': 'password-1'}).status_code == 403
    card = company.get(f'/company/drives/{drive}/applications').json['applications'][0]
    assert company.put(f"/company/applications/{card['id']}", {'status': 'selected'}).status_code == 400
    admin.post(f'/admin/students/{student.id}/action', {'action': 'unblacklist'})
    assert student.get('/student/dashboard').status_code == 200


def test_drives_stop_with_their_company_and_return_as_they_were(admin, company, student):
    was_open, was_pending = new_drive(admin, company), new_drive(admin, company, approve=False)
    was_closed = new_drive(admin, company)
    company.post(f'/company/drives/{was_closed}/action', {'action': 'close'})

    def statuses():
        return {item['id']: item['status'] for item in admin.get('/admin/drives').json}

    for stop, back in (('blacklist', 'unblacklist'), ('reject', 'approve')):
        admin.post(f'/admin/companies/{company.id}/action', {'action': stop})
        assert set(statuses().values()) == {'cancelled'}
        assert company.get('/company/dashboard').status_code == 403
        assert student.get('/student/drives').json == []
        assert student.post(f'/student/drives/{was_open}/apply').status_code == 400
        admin.post(f'/admin/companies/{company.id}/action', {'action': back})
        assert statuses() == {was_open: 'approved', was_pending: 'pending', was_closed: 'closed'}


def test_who_can_apply(admin, company):
    drive = new_drive(admin, company, min_cgpa=8, eligible_year=4, eligible_branches='Computer Science, Data Science')
    refused = {
        'low': ({'cgpa': 7.9}, 'CGPA'), 'young': ({'year': 3}, 'year'), 'other': ({'branch': 'Civil'}, 'Only for'),
    }
    for name, (fields, reason) in refused.items():
        person = new_student(name, **fields)
        answer = person.post(f'/student/drives/{drive}/apply')
        assert answer.status_code == 400 and reason in answer.json['message']
        assert person.get('/student/drives').json[0]['eligible'] is False
        assert person.get('/student/drives?eligible_only=true').json == []
    fine = new_student('fine', branch='data science', cgpa=8)
    assert fine.post(f'/student/drives/{drive}/apply').status_code == 201
    assert 'already applied' in fine.post(f'/student/drives/{drive}/apply').json['message']


def test_after_the_deadline(admin, company, student):
    drive = new_drive(admin, company)
    assert len(student.get('/student/drives').json) == 1
    with app.app_context():
        # Straight in the database, so the cached list does not hear about it. The deadline is still kept.
        db.session.get(Drive, drive).application_deadline = utc_now() - timedelta(minutes=1)
        db.session.commit()
    assert 'deadline' in student.post(f'/student/drives/{drive}/apply').json['message']
    company.post(f'/company/drives/{drive}/action', {'action': 'close'})
    assert 'deadline' in admin.post(f'/admin/drives/{drive}/action', {'action': 'approve'}).json['message']


def test_two_clicks_at_once_make_one_application(admin, company, student):
    drive, together, answers = new_drive(admin, company), Barrier(4), []
    tabs = [Person().login('asha@college.example') for _ in range(4)]

    def click(tab):
        together.wait()
        answers.append(tab.post(f'/student/drives/{drive}/apply').status_code)

    threads = [Thread(target=click, args=(tab,)) for tab in tabs]
    [thread.start() for thread in threads]
    [thread.join() for thread in threads]
    assert sorted(answers) == [201, 400, 400, 400]
    with app.app_context():
        assert Application.query.count() == 1


def test_two_recruiters_with_one_candidate(admin, company, student):
    drive = new_drive(admin, company)
    student.post(f'/student/drives/{drive}/apply')
    colleague = Person().login(company.email)
    card = colleague.get(f'/company/drives/{drive}/applications').json['applications'][0]
    path = f"/company/applications/{card['id']}"
    assert company.put(path, {'status': 'rejected', 'updated_at': card['updated_at']}).status_code == 200
    late = colleague.put(path, {'status': 'selected', 'updated_at': card['updated_at']})
    assert late.status_code == 409 and late.json['code'] == 'changed'


def test_marks_are_fixed_once_somebody_relied_on_them(admin, company, student):
    drive = new_drive(admin, company)
    assert student.put('/student/profile', {'cgpa': 9.1}).status_code == 200
    student.post(f'/student/drives/{drive}/apply')
    assert student.put('/student/profile', {'cgpa': 10}).status_code == 400
    assert student.put('/student/profile', {'cgpa': 9.1, 'year': 4, 'skills': 'SQL'}).status_code == 200
    assert admin.put(f'/admin/students/{student.id}', {'cgpa': 8.8}).status_code == 200
    assert student.get('/student/profile').json['cgpa'] == 8.8


def test_nobody_reaches_the_things_of_others(admin, company, student):
    drive = new_drive(admin, company)
    student.post(f'/student/drives/{drive}/apply')
    card = company.get(f'/company/drives/{drive}/applications').json['applications'][0]
    company.put(f"/company/applications/{card['id']}", {'status': 'placed'})
    placement = student.get('/student/placements').json[0]['id']
    export = student.post('/student/export/applications').json

    rival, other = new_company(admin, 'Rival'), new_student('ravi')
    assert rival.get(f'/company/drives/{drive}/applications').status_code == 404
    assert rival.put(f"/company/applications/{card['id']}", {'status': 'rejected'}).status_code == 404
    assert rival.post(f'/company/drives/{drive}/action', {'action': 'remove'}).status_code == 404
    assert other.get(f'/student/placements/{placement}/confirmation').status_code == 403
    assert other.get(f"/student/export/{export['task_id']}").status_code == 404
    assert other.get(f"/student/export/download/{export['filename']}").status_code == 404
    assert student.get(f"/student/export/download/{export['filename']}").status_code == 200
    for person, path in ((student, '/admin/students'), (company, '/admin/mail'), (student, '/company/dashboard'), (admin, '/student/profile')):
        assert person.get(path).status_code == 403


def test_resumes(admin, company, student):
    def upload(name, data):
        return student.post('/student/profile/resume', data={'resume': (io.BytesIO(data), name)})

    assert upload('cv.pdf', b'<script>alert(1)</script>').status_code == 400
    assert upload('cv.docx', PDF).status_code == 400
    assert upload('cv.html', PDF).status_code == 400
    assert '2 MB' in upload('cv.pdf', PDF + b' ' * 2 * 1024 * 1024).json['message']
    assert '2 MB' in upload('cv.pdf', PDF + b' ' * 4 * 1024 * 1024).json['message']
    assert upload('../../my cv.pdf', PDF).json['filename'] == 'my_cv.pdf'

    path = f'/resumes/{student.id}'
    assert student.get(path).data == PDF and admin.get(path).data == PDF
    assert company.get(path).status_code == 404
    assert new_student('ravi').get(path).status_code == 404
    assert Person().get(path).status_code == 401
    drive = new_drive(admin, company)
    student.post(f'/student/drives/{drive}/apply')
    assert company.get(path).data == PDF
    assert new_company(admin, 'Rival').get(path).status_code == 404


def test_the_csv(admin, company):
    student = new_student('meera', name='=HYPERLINK("http://x")')
    drive = new_drive(admin, company, job_title='Café, senior')
    student.post(f'/student/drives/{drive}/apply')
    export = student.post('/student/export/applications').json
    assert export['status'] == 'done'
    assert student.get(f"/student/export/{export['task_id']}").json['status'] == 'done'
    answer = student.get(f"/student/export/download/{export['filename']}")
    rows = list(csv.reader(io.StringIO(answer.data.decode('utf-8-sig'))))
    assert rows[1][1].startswith("'=") and rows[1][3] == 'Café, senior'
    assert 'CSV' in admin.get('/admin/mail').json['mails'][0]['subject']


def test_search_finds_only_what_it_should(admin, company, student):
    new_student('ravi', branch='Civil')
    new_company(admin, 'Beta')
    new_drive(admin, company)
    assert [item['name'] for item in admin.get('/admin/students?search=ravi').json] == ['Ravi']
    assert [item['name'] for item in admin.get('/admin/companies?search=beta').json] == ['Beta']
    assert admin.get('/admin/students?search=%25').json == []
    assert len(student.get('/student/drives?search=acme').json) == 1
    assert student.get('/student/drives?search=nothing').json == []


@pytest.mark.parametrize('fields', [
    {'cgpa': 'nan'}, {'cgpa': 11}, {'cgpa': 'x'}, {'year': 0}, {'year': '3.5'}, {'email': 'not an email'}, {'password': 'short'},
    {'name': 'x' * 101}, {'name': None}, {'roll_no': 'x' * 21}, {'phone': 'call me'}, {'skills': 'x' * 501}, {'email': ['a@b.c', 1]},
])
def test_registration_refuses_nonsense(fields):
    answer = Person().post('/auth/register/student', {
        'name': 'Asha', 'email': 'asha@college.example', 'password': 'password-1', 'roll_no': 'R1', 'branch': 'Civil',
        'cgpa': 8, 'year': 4, **fields})
    assert answer.status_code == 400 and answer.json['message']


def test_strange_requests_get_a_clear_answer(admin, company, student):
    assert admin.get('/admin/mail/99999999999999999999').status_code == 404
    assert company.put('/company/applications/12345', {'status': 'placed'}).status_code == 404
    assert Person().send('POST', '/auth/login', data='email=x', headers={'Content-Type': 'text/plain'}).status_code == 415
    assert Person().send('POST', '/auth/login', data='{', headers={'Content-Type': 'application/json'}).status_code == 400
    assert Person().post('/auth/login', {'email': {'a': 1}, 'password': ['x']}).status_code == 401
    assert Person().get('/nothing').json['message']
    for fields in ({'application_deadline': soon(days=-1)}, {'application_deadline': 'soon'}, {'min_cgpa': 12}, {'min_cgpa': 'nan'}):
        assert company.post('/company/drives', {
            'job_title': 'A', 'job_description': 'B', 'application_deadline': soon(), **fields}).status_code == 400
    assert company.put('/company/profile', {'website': 'javascript:alert(1)'}).status_code == 400
    assert company.put('/company/profile', {'website': 'acme.example'}).json['company']['website'] == 'https://acme.example'


def test_a_drive_can_be_corrected_until_students_see_it(admin, company, student):
    drive = new_drive(admin, company, approve=False)
    fields = {'job_title': 'Designer', 'job_description': 'Draw', 'application_deadline': soon()}
    admin.post(f'/admin/drives/{drive}/action', {'action': 'reject'})
    assert company.put(f'/company/drives/{drive}', fields).json['drive']['status'] == 'pending'
    admin.post(f'/admin/drives/{drive}/action', {'action': 'approve'})
    assert company.put(f'/company/drives/{drive}', fields).status_code == 400
    student.post(f'/student/drives/{drive}/apply')
    assert 'closed instead' in company.post(f'/company/drives/{drive}/action', {'action': 'remove'}).json['message']
    empty = new_drive(admin, company)
    company.post(f'/company/drives/{empty}/action', {'action': 'remove'})
    assert [item['id'] for item in company.get('/company/drives').json] == [drive]


def test_answers_are_never_stored_on_the_way(student):
    answer = student.get('/student/dashboard')
    assert answer.headers['Cache-Control'] == 'no-store' and answer.headers['X-Content-Type-Options'] == 'nosniff'


def test_an_old_database_gets_the_new_columns(admin):
    from database import set_up_database
    from models import AppState
    with app.app_context():
        with db.engine.begin() as connection:
            connection.execute(db.text('ALTER TABLE drive DROP COLUMN status_before_cancel'))
            connection.execute(db.update(AppState).where(AppState.name == 'shape').values(text='old'))
        set_up_database(app)
        assert Drive.query.all() == [] and User.query.count() == 1 and Placement.query.count() == 0
