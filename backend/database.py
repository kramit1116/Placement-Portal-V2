import hashlib
import os
import secrets

from sqlalchemy import inspect, text
from sqlalchemy.exc import SQLAlchemyError
from werkzeug.security import generate_password_hash

from extensions import db
from models import AppState, ResumeFile, StudentProfile, User


def table_shape():
    names = sorted(f'{table.name}.{column.name}' for table in db.metadata.tables.values() for column in table.columns)
    return hashlib.sha256(' '.join(names).encode()).hexdigest()


def set_up_database(app):
    """Create the tables and the first admin. Safe when several copies of the app start at the same moment."""
    shape = table_shape()
    try:
        ready = db.session.scalar(db.select(AppState.text).where(AppState.name == 'shape')) == shape
    except SQLAlchemyError:
        ready = False
    db.session.remove()
    if ready:
        return

    with db.engine.begin() as connection:
        if connection.dialect.name == 'postgresql':
            connection.execute(text('SELECT pg_advisory_xact_lock(20261224)'))
        db.metadata.create_all(connection)
        add_missing_columns(connection)
        for name, start in (('data', secrets.token_hex(4)), ('shape', '')):
            if not connection.execute(db.select(AppState.name).where(AppState.name == name)).first():
                connection.execute(db.insert(AppState).values(name=name, number=0, text=start))
        create_admin(app, connection)
        connection.execute(db.update(AppState).where(AppState.name == 'shape').values(text=shape))

    import_old_resumes(app)
    if app.config['DEMO']:
        from demo import fill_demo_if_empty
        fill_demo_if_empty()


def create_admin(app, connection):
    if connection.execute(db.select(User.id).where(User.role == 'admin', User.is_demo.is_not(True))).first():
        return
    password = app.config['ADMIN_PASSWORD']
    if not password:
        app.logger.warning('No admin was created: set ADMIN_PASSWORD and start again with an empty database.')
        return
    connection.execute(db.insert(User).values(
        name='Admin', email=app.config['ADMIN_EMAIL'], role='admin', is_active=True,
        pass_hash=generate_password_hash(password)))


def add_missing_columns(connection):
    """A database made by an earlier version keeps its rows and gets the columns that were added since."""
    quote = connection.dialect.identifier_preparer.quote
    for table in db.metadata.sorted_tables:
        present = {column['name'] for column in inspect(connection).get_columns(table.name)}
        for column in table.columns:
            if column.name not in present:
                kind = column.type.compile(connection.dialect)
                connection.execute(text(f'ALTER TABLE {quote(table.name)} ADD COLUMN {quote(column.name)} {kind}'))


def import_old_resumes(app):
    """Resumes used to be files in backend/uploads. Bring them into the database once."""
    folder = os.path.join(app.root_path, 'uploads')
    if not os.path.isdir(folder):
        return
    for student in StudentProfile.query.filter(StudentProfile.resume_filename.is_not(None)).all():
        path = os.path.join(folder, os.path.basename(student.resume_filename))
        if db.session.get(ResumeFile, student.id) is None and os.path.isfile(path):
            with open(path, 'rb') as file:
                kind = path.rsplit('.', 1)[-1].lower()[:4]
                db.session.add(ResumeFile(student_id=student.id, kind=kind, data=file.read()))
    db.session.commit()
