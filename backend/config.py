import os 

from dotenv import load_dotenv

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
load_dotenv(os.path.join(BASE_DIR,".env"))

class Config:
    SECRET_KEY = os.getenv('SECRET_KEY')
    JWT_SECRET_KEY = os.getenv('JWT_SECRET_KEY')
    SQLALCHEMY_DATABASE_URI = 'sqlite:///' + os.path.join(BASE_DIR, 'ppa2.db')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    CORS_ORIGINS = ["http://localhost:5173"]

    REDIS_URL = os.environ.get('REDIS_URL', "redis://localhost:6379/0")
    CELERY_BROKER_URL = REDIS_URL 
    CELERY_RESULT_BACKEND = REDIS_URL
    CACHE_TYPE = "RedisCache"
    CACHE_REDIS_URL = REDIS_URL
    CACHE_DEFAULT_TIMEOUT = 120

    UPLOAD_FOLDER = os.path.join(BASE_DIR, "uploads")
    EXPORT_FOLDER = os.path.join(BASE_DIR, "exports")
    MAX_CONTENT_LENGTH = 10 * 1024 * 1024