from app import app  
from extensions import celery
import tasks  


if __name__ == "__main__":
    print("Use: celery -A celery_worker.celery worker --beat --loglevel=info")