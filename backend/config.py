import os
from datetime import timedelta

from dotenv import load_dotenv

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
load_dotenv(os.path.join(BASE_DIR, ".env"))

DEPLOYED = bool(os.getenv('VERCEL'))


def flag(name, default):
    return os.getenv(name, str(default)).strip().lower() in ('1', 'true', 'yes')


def database_uri():
    uri = os.getenv('DATABASE_URL') or os.getenv('SQLALCHEMY_DATABASE_URI')
    if not uri:
        if DEPLOYED:
            raise RuntimeError('Set DATABASE_URL: a deployed copy cannot keep its data in a SQLite file.')
        uri = 'sqlite:///' + os.path.join(BASE_DIR, 'ppa2.db')
    # Hosts hand out postgres:// addresses, which SQLAlchemy does not accept.
    if uri.startswith('postgres://'):
        uri = uri.replace('postgres://', 'postgresql://', 1)
    return uri


def secret_key():
    key = os.getenv('SECRET_KEY')
    if not key and DEPLOYED:
        raise RuntimeError('Set SECRET_KEY: without it nobody stays logged in.')
    return key or 'only-for-development-on-your-own-machine'


class Config:
    DEPLOYED = DEPLOYED
    # DEMO=1 adds one-click logins and sample data, and never sends a real mail.
    DEMO = flag('DEMO', False)

    SECRET_KEY = secret_key()
    SQLALCHEMY_DATABASE_URI = database_uri()
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    if SQLALCHEMY_DATABASE_URI.startswith('postgresql'):
        # A hosted database closes idle connections, so test each one before using it.
        SQLALCHEMY_ENGINE_OPTIONS = {'pool_pre_ping': True, 'pool_recycle': 280, 'pool_size': 2, 'max_overflow': 3}

    # The browser keeps the token in a cookie that scripts cannot read. API clients can send it as a Bearer header.
    JWT_SECRET_KEY = os.getenv('JWT_SECRET_KEY') or SECRET_KEY
    JWT_TOKEN_LOCATION = ['headers', 'cookies']
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(days=7)
    JWT_SESSION_COOKIE = False
    JWT_COOKIE_SECURE = DEPLOYED
    JWT_COOKIE_SAMESITE = 'Lax'
    JWT_COOKIE_CSRF_PROTECT = True
    JWT_ACCESS_COOKIE_PATH = '/api'

    # On your own machine Redis is looked for at its usual address. Online there is none unless REDIS_URL names one.
    REDIS_URL = os.getenv('REDIS_URL', '' if DEPLOYED else 'redis://localhost:6379/0')
    CACHE_DEFAULT_TIMEOUT = 120
    CACHE_KEY_PREFIX = 'placement_portal_'

    MAIL_SERVER = os.environ.get('MAIL_SERVER', 'smtp.gmail.com')
    MAIL_PORT = int(os.environ.get('MAIL_PORT', 587))
    MAIL_USE_TLS = flag('MAIL_USE_TLS', True)
    MAIL_USERNAME = os.environ.get('MAIL_USERNAME', "")
    MAIL_PASSWORD = os.environ.get("MAIL_PASSWORD", "")
    MAIL_DEFAULT_SENDER = os.environ.get("MAIL_DEFAULT_SENDER") or MAIL_USERNAME or "kramit1116@gmail.com"
    MAIL_SUPPRESS_SEND = flag('MAIL_SUPPRESS_SEND', True)
    # Without all of these a message only goes to the outbox, where the admin can read it.
    MAIL_LIVE = bool(MAIL_USERNAME and MAIL_PASSWORD) and not MAIL_SUPPRESS_SEND and not DEMO

    ADMIN_EMAIL = os.getenv('ADMIN_EMAIL', 'kramit1116@gmail.com').strip().lower()
    ADMIN_PASSWORD = os.getenv('ADMIN_PASSWORD') or (None if DEPLOYED else '123')
    CRON_SECRET = os.getenv('CRON_SECRET', '')

    REMINDER_DEADLINE_DAYS = int(os.getenv('REMINDER_DEADLINE_DAYS', 7))
    REMINDER_INTERVIEW_DAYS = int(os.getenv('REMINDER_INTERVIEW_DAYS', 3))
    REPORT_DAY = int(os.getenv('REPORT_DAY', 1))

    MAX_RESUME_BYTES = 2 * 1024 * 1024
    MAX_CONTENT_LENGTH = 3 * 1024 * 1024
