"""Sample data for DEMO=1. Every name, company and number here is made up, and every date is counted from today."""
import random
import secrets
from datetime import timedelta

from flask import current_app
from sqlalchemy import text
from werkzeug.security import generate_password_hash

from clock import from_ist, to_ist, utc_now
from extensions import db
from models import (
    Application, AppState, CompanyProfile, Drive, JobRun, LoginFailure, Placement, ResumeFile, StudentProfile, User,
)

CS, IT, DS, EC = 'Computer Science', 'Information Technology', 'Data Science', 'Electronics and Communication'
EE, ME, CE, CH = 'Electrical', 'Mechanical', 'Civil', 'Chemical'

# The first student and the first company are the ones behind the demo login.
STUDENTS = [
    ('Ananya Iyer', CS, 4, 8.6, 'Python, Flask, SQL, Vue'),
    ('Arjun Reddy', CS, 4, 8.1, 'Java, Spring, MySQL'),
    ('Fatima Sheikh', IT, 4, 9.1, 'JavaScript, React, Node'),
    ('Harpreet Singh', EC, 4, 7.4, 'C, Embedded C, PCB design'),
    ('Ishita Banerjee', DS, 4, 9.3, 'Python, pandas, scikit-learn, SQL'),
    ('Joel Fernandes', CS, 4, 7.9, 'Go, Docker, Linux'),
    ('Kavya Menon', IT, 4, 8.4, 'Python, Django, PostgreSQL'),
    ('Lakshmi Pillai', EC, 4, 8.8, 'Verilog, MATLAB, C'),
    ('Mohammed Ansari', ME, 4, 7.6, 'SolidWorks, AutoCAD, GD&T'),
    ('Neha Kulkarni', CS, 4, 8.9, 'C++, data structures, Python'),
    ('Omkar Patil', ME, 4, 8.2, 'CATIA, Ansys, Python'),
    ('Pooja Rawat', DS, 4, 8.0, 'R, SQL, Tableau'),
    ('Rahul Meena', CE, 4, 7.1, 'STAAD.Pro, AutoCAD, surveying'),
    ('Ritika Sharma', CS, 4, 9.0, 'Kotlin, Android, Firebase'),
    ('Rohan Das', IT, 4, 7.7, 'PHP, Laravel, MySQL'),
    ('Saanvi Rao', EC, 4, 8.3, 'Python, signal processing, C++'),
    ('Sameer Khan', EE, 4, 7.8, 'Power systems, MATLAB, PLC'),
    ('Shreya Ghosh', CS, 4, 8.5, 'TypeScript, Vue, testing'),
    ('Siddharth Jain', DS, 4, 8.7, 'Python, PyTorch, statistics'),
    ('Tanvi Deshpande', IT, 4, 8.2, 'Java, Selenium, SQL'),
    ('Varun Nair', CS, 4, 6.8, 'HTML, CSS, JavaScript'),
    ('Zoya Mirza', EE, 4, 8.6, 'Control systems, Simulink, C'),
    ('Aditya Bhatt', CS, 3, 8.4, 'Python, Git, SQL'),
    ('Divya Chauhan', DS, 3, 8.8, 'Python, statistics, Excel'),
    ('Karthik Subramanian', EC, 3, 7.9, 'C, Arduino, Python'),
    ('Manpreet Kaur', IT, 3, 8.1, 'JavaScript, Figma, HTML'),
    ('Nikhil Joshi', ME, 3, 7.3, 'SolidWorks, 3D printing'),
    ('Tenzin Lhamo', CE, 3, 8.0, 'AutoCAD, QGIS'),
]

COMPANIES = [
    ('Kaveri Systems', 'Software', 'Bengaluru', '98450 11223', 'approved',
     'We build billing and stock software for small shops across south India. About 140 people, most of them engineers.'),
    ('Nilgiri Analytics', 'Data and research', 'Chennai', '98410 33445', 'approved',
     'We measure things for hospitals and schools and explain what the numbers mean. A team of 60.'),
    ('Sahyadri Motors', 'Automobile', 'Pune', '98220 55667', 'approved',
     'We design and make electric three-wheelers. Our plant is in Chakan.'),
    ('Gomti Payments', 'Fintech', 'Lucknow', '94150 77889', 'approved',
     'We run payment machines for markets in eight states.'),
    ('Chilika Health', 'Health technology', 'Bhubaneswar', '94370 22110', 'approved',
     'We make monitors that small clinics can afford, and the software behind them.'),
    ('Aravalli Infra', 'Construction', 'Jaipur', '94140 99001', 'approved',
     'Bridges, flyovers and water works in Rajasthan and Gujarat.'),
    ('Konkan Robotics', 'Robotics', 'Goa', '98230 44556', 'pending',
     'We build robots that clean ship hulls. This is our first campus season.'),
    ('Teesta Learning', 'Education', 'Siliguri', '94340 66778', 'pending',
     'Bengali, Nepali and Hindi science lessons for classes 6 to 10.'),
    ('Rapid Rozgar', 'Recruitment', 'Delhi', '98110 00112', 'approved',
     'Asked students to pay for their interviews.'),
]
BLACKLISTED = 'Rapid Rozgar'

# company, title, salary, lowest CGPA, year, branches, skills, days until the deadline, status, then how many
# applicants stand at: applied, shortlisted, interview, selected, placed, rejected
DRIVES = [
    (0, 'Backend engineer', '12 LPA', 7.5, 4, (CS, IT, DS), 'Python, Flask, SQL', 5, 'approved', (5, 3, 2, 1, 0, 2),
     'You will work on the service that adds up a day of sales for 9,000 shops. We write Python and SQL, review each '
     'other\'s work, and go live twice a week.\n\nThe process: a take-home task, one long interview, and a talk with the team.'),
    (0, 'Support engineer', '6.5 LPA', 6.5, 4, (), 'Linux, SQL, clear writing', -6, 'closed', (0, 0, 0, 1, 3, 4),
     'You help shop owners when their billing stops, find out why, and make sure it does not happen again. Hindi or '
     'Kannada or Tamil is a must.'),
    (0, 'Frontend intern, six months', '35,000 a month', 7.0, 3, (CS, IT), 'Vue, CSS', 12, 'pending', (),
     'A paid internship from January to June with the team that builds our web counter. You will ship real screens, '
     'with a mentor next to you.'),
    (1, 'Data analyst', '9 LPA', 8.0, 4, (CS, DS, IT), 'SQL, Python, statistics', 2, 'approved', (4, 2, 2, 0, 0, 1),
     'Clean survey data, answer questions with it, and write the answer so that a headmaster can use it.'),
    (1, 'Machine learning engineer', '14 LPA', 8.5, 4, (CS, DS), 'Python, PyTorch, SQL', 9, 'approved', (3, 1, 0, 0, 0, 0),
     'Models that read handwritten hospital forms in six Indian languages. You bring care for data and patience for '
     'edge cases.'),
    (2, 'Graduate engineer trainee', '7.2 LPA', 7.0, 4, (ME, EE, EC), 'SolidWorks, CATIA, electric drives', 4, 'approved',
     (3, 2, 1, 1, 0, 0),
     'One year through design, testing and the shop floor in Chakan, then you choose a team.'),
    (2, 'Battery systems engineer', '9.5 LPA', 7.5, 4, (EE, EC), 'MATLAB, power electronics', -12, 'closed',
     (0, 0, 0, 0, 2, 1),
     'Work on the battery management of our three-wheelers, from the test bench to the road.'),
    (3, 'Software engineer, payments', '16 LPA', 8.0, 4, (CS, IT), 'Go, Java, distributed systems', 0, 'approved',
     (4, 2, 2, 0, 0, 1),
     'A payment must never be counted twice. You will help us keep that promise for two million payments a day.'),
    (3, 'Quality engineer', '8 LPA', 7.0, 4, (CS, IT, EC), 'Selenium, Java, curiosity', 7, 'approved', (3, 0, 0, 0, 0, 0),
     'Break our payment machines before our customers do, then write the test that keeps them whole.'),
    (4, 'Embedded engineer', '10 LPA', 7.5, 4, (EC, EE), 'C, microcontrollers, SPI', 6, 'approved', (2, 1, 1, 0, 0, 0),
     'Firmware for a heart monitor that has to run a full day on one battery.'),
    (4, 'Full stack developer', '11 LPA', 7.5, 4, (CS, IT), 'Python, JavaScript, PostgreSQL', -20, 'closed',
     (0, 0, 0, 0, 2, 3),
     'The web side of our monitors: a nurse sees twenty beds on one screen, and nothing may be late.'),
    (5, 'Site engineer', '6 LPA', 6.5, 4, (CE, ME), 'AutoCAD, STAAD.Pro, surveying', 10, 'approved', (1, 1, 0, 0, 0, 0),
     'You run a part of a site near Udaipur with a senior engineer: drawings, quantities, people and safety.'),
    (5, 'Planning engineer', '6.8 LPA', 7.0, 4, (CE,), 'MS Project, quantity survey', 15, 'pending', (),
     'Plan the order of work for two flyovers so that the road below stays open.'),
    (3, 'Summer intern, risk', '30,000 a month', 7.5, 3, (CS, DS, IT), 'SQL, Python', 18, 'approved', (2, 0, 0, 0, 0, 0),
     'Eight weeks with the team that spots strange payments. Third year students are welcome.'),
    (8, 'Business associate', '12 LPA', 0, 0, (), 'Talking to people', 8, 'cancelled', (3, 0, 0, 0, 0, 0),
     'Earn while you learn. Small joining fee.'),
]

# Where the demo student stands: drive title, stage
DEMO_STUDENT = [
    ('Software engineer, payments', 'interview_scheduled'), ('Backend engineer', 'shortlisted'),
    ('Machine learning engineer', 'applied'), ('Full stack developer', 'rejected'), ('Support engineer', 'selected'),
]

FEEDBACK = {
    'shortlisted': ['Strong project work.', 'Clear answers in the form, call soon.', ''],
    'interview_scheduled': ['Bring one project you can explain in ten minutes.', 'Online, the link comes by mail.', ''],
    'selected': ['The offer letter is on its way.', 'Very good second round.'],
    'placed': ['Joined the group call, all papers in.', 'Offer accepted.'],
    'rejected': ['Good basics, but we need more SQL for this team.', 'Please try again next season.', 'The seats are filled.'],
    'applied': [''],
}


def fill_demo_if_empty():
    if not User.query.filter_by(is_demo=True).first():
        reset_demo(only_if_empty=True)


def reset_demo(only_if_empty=False):
    """Throw everything away and write the sample data again, in one step that others never see half done."""
    if db.engine.dialect.name == 'postgresql':
        db.session.execute(text('SELECT pg_advisory_xact_lock(20261225)'))
    is_demo_database = User.query.filter_by(is_demo=True).first() is not None
    if is_demo_database and only_if_empty:
        # Another copy of the app was faster and has just done it.
        db.session.rollback()
        return 'The demo is already there.'
    if not is_demo_database and User.query.filter(User.role != 'admin').first():
        db.session.rollback()
        current_app.logger.warning('DEMO is on, but this database holds real accounts.')
        return 'This database holds real accounts, so the demo leaves it alone.'

    keep = (AppState, JobRun, LoginFailure, User)
    for table in reversed(db.metadata.sorted_tables):
        if table not in [model.__table__ for model in keep]:
            db.session.execute(table.delete())
    User.query.filter(db.or_(User.role != 'admin', User.is_demo.is_(True))).delete(synchronize_session=False)
    db.session.expire_all()

    write_sample_data()
    db.session.execute(db.update(AppState).where(AppState.name == 'data').values(number=AppState.number + 1))
    db.session.commit()

    from tasks import send_daily_reminders, send_monthly_report
    send_monthly_report()
    send_daily_reminders()
    return 'The demo has fresh sample data.'


def at(days, hour, minute=0):
    """That time of day in India, so many days from today."""
    day = to_ist(utc_now()).replace(tzinfo=None, hour=hour, minute=minute, second=0, microsecond=0) + timedelta(days=days)
    return from_ist(day)


def working_day(days):
    """No interviews on a Sunday."""
    return days + 1 if (to_ist(utc_now()) + timedelta(days=days)).weekday() == 6 else days


def write_sample_data():
    dice = random.Random(24)
    # Nobody logs in with a password here: the demo login needs none, and nobody knows this one.
    pass_hash = generate_password_hash(secrets.token_hex(16))

    def account(name, email, role, demo=False, active=True):
        return User(name=name, email=email, role=role, pass_hash=pass_hash, is_demo=demo, is_active=active)

    db.session.add(account('Placement office', 'office@college.example', 'admin', demo=True))

    students = []
    for number, (name, branch, year, cgpa, skills) in enumerate(STUDENTS):
        roll_no = f"{to_ist(utc_now()).year % 100 - year + 1}F1{number * 37 + 1204:06d}"
        school = dice.choice(['Kendriya Vidyalaya', 'Jawahar Navodaya Vidyalaya', 'City Public School'])
        profile = StudentProfile(
            user=account(name, f"{name.lower().replace(' ', '.')}@college.example", 'student', demo=number == 0),
            roll_no=roll_no, branch=branch, year=year, cgpa=cgpa, skills=skills,
            phone=f'9{dice.randrange(10**8, 10**9)}',
            education=f'B.Tech {branch}, year {year}\n12th: {dice.randrange(78, 97)}%, {school}\n10th: {dice.randrange(80, 98)}%, {school}')
        if number % 7 != 6:
            profile.resume_filename = f"{name.replace(' ', '_')}_resume.pdf"
            profile.resume = ResumeFile(kind='pdf', data=sample_resume(profile, name))
        students.append(profile)

    companies = []
    for number, (name, industry, location, phone, approval, description) in enumerate(COMPANIES):
        site = name.lower().replace(' ', '')
        companies.append(CompanyProfile(
            user=account(name, f'hr@{site}.example', 'company', demo=number == 0, active=name != BLACKLISTED),
            industry=industry, location=location, hr_contact=phone, website=f'https://{site}.example',
            description=description, approval_status=approval))
    db.session.add_all(students + companies)
    db.session.flush()

    placed = {students[0].id}
    interview_slot = 0
    for (company, title, salary, min_cgpa, year, branches, skills, deadline, status, counts, description) in DRIVES:
        opened = max(3, 24 - max(deadline, 0))
        deadline_at = at(deadline, 23, 59) if deadline == 0 else at(deadline, 18)
        drive = Drive(
            company_id=companies[company].id, job_title=title, job_description=description, required_skills=skills,
            min_cgpa=min_cgpa, eligible_branches=', '.join(branches) or 'all', eligible_year=year, salary=salary,
            application_deadline=deadline_at, status=status,
            status_before_cancel='approved' if status == 'cancelled' else None,
            created_at=at(min(deadline, 0) - opened, 10, 20) if status != 'pending' else at(-1, 16, 5))
        db.session.add(drive)
        db.session.flush()

        pool = [student for student in students[1:]
                if student.cgpa >= min_cgpa and student.year >= year and (not branches or student.branch in branches)]
        dice.shuffle(pool)
        entries = [(students[0], stage) for wanted, stage in DEMO_STUDENT if wanted == title]
        for stage, number in zip(('applied', 'shortlisted', 'interview_scheduled', 'selected', 'placed', 'rejected'), counts):
            for _ in range(number):
                student = next((item for item in pool if stage != 'placed' or item.id not in placed), None)
                if student is None:
                    break
                pool.remove(student)
                entries.append((student, stage))
                if stage == 'placed':
                    placed.add(student.id)

        last_day = min(deadline, 0)
        for student, stage in entries:
            applied_at = at(last_day - dice.randrange(3, max(4, opened - 1)), dice.randrange(9, 22), dice.randrange(60))
            updated_at = applied_at if stage == 'applied' else at(last_day - dice.randrange(1, 3), dice.randrange(10, 18), dice.randrange(60))
            interview = None
            if stage == 'interview_scheduled':
                interview = at(working_day(1 + interview_slot // 3), 11 + (interview_slot % 3) * 2, 30 if interview_slot % 2 else 0)
                interview_slot += 1
            elif stage in ('selected', 'placed'):
                interview = at(last_day - 5, 11)
            db.session.add(Application(
                student_id=student.id, drive_id=drive.id, status=stage, applied_at=applied_at, updated_at=updated_at,
                interview_datetime=interview, feedback=dice.choice(FEEDBACK[stage])))
            if stage == 'placed':
                db.session.add(Placement(
                    student_id=student.id, company_id=drive.company_id, drive_id=drive.id, job_title=title, salary=salary,
                    joining_date=at(190, 0).replace(day=1, hour=0), created_at=updated_at))

    # The demo student also has one placement of last summer, so that the confirmation letter can be tried.
    summer = Drive(
        company_id=companies[1].id, job_title='Summer intern, surveys', salary='25,000 a month', min_cgpa=7.5, eligible_year=3,
        job_description='Eight weeks of field data from 40 schools.', required_skills='Excel, Python', eligible_branches='all',
        application_deadline=at(-240, 18), status='closed', created_at=at(-270, 10))
    db.session.add(summer)
    db.session.flush()
    db.session.add(Application(
        student_id=students[0].id, drive_id=summer.id, status='placed', applied_at=at(-262, 20, 14), updated_at=at(-228, 15, 40),
        interview_datetime=at(-233, 11), feedback='A pleasure to work with.'))
    db.session.add(Placement(
        student_id=students[0].id, company_id=companies[1].id, drive_id=summer.id, job_title=summer.job_title,
        salary=summer.salary, joining_date=at(-205, 0).replace(hour=0), created_at=at(-228, 15, 40)))
    db.session.flush()


def sample_resume(profile, name):
    """A real one-page PDF, written by hand so that the demo needs no PDF library."""
    lines = [
        (24, name), (12, f'{profile.branch}, year {profile.year}   |   CGPA {profile.cgpa}   |   Roll number {profile.roll_no}'),
        (15, ''), (15, 'Skills'), (12, profile.skills), (15, ''), (15, 'Education'),
        *[(12, line) for line in profile.education.split('\n')],
        (15, ''), (10, 'A made-up resume for the Placement Portal demo.'),
    ]
    drawing, height = [], 770
    for size, line in lines:
        safe = line.replace('\\', r'\\').replace('(', r'\(').replace(')', r'\)')
        drawing.append(f'BT /F1 {size} Tf 60 {height} Td ({safe}) Tj ET')
        height -= size + 10
    stream = '\n'.join(drawing).encode('latin-1', 'replace')
    objects = [
        b'<< /Type /Catalog /Pages 2 0 R >>',
        b'<< /Type /Pages /Kids [3 0 R] /Count 1 >>',
        b'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] /Contents 4 0 R /Resources << /Font << /F1 5 0 R >> >> >>',
        b'<< /Length %d >>\nstream\n%s\nendstream' % (len(stream), stream),
        b'<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>',
    ]
    pdf, places = b'%PDF-1.4\n', []
    for number, content in enumerate(objects, 1):
        places.append(len(pdf))
        pdf += b'%d 0 obj\n%s\nendobj\n' % (number, content)
    table = len(pdf)
    pdf += b'xref\n0 6\n0000000000 65535 f \n' + b''.join(b'%010d 00000 n \n' % place for place in places)
    return pdf + b'trailer << /Size 6 /Root 1 0 R >>\nstartxref\n%d\n%%%%EOF\n' % table
