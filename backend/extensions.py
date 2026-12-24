from flask_sqlalchemy import SQLAlchemy
from flask_jwt_extended import JWTManager
from flask_caching import Cache
from celery import Celery, Task
from flask_mail import Mail

db = SQLAlchemy()
jwt = JWTManager()
cache = Cache()
celery = Celery(__name__)
mail = Mail()


def redis_answers(url):
    if not url:
        return False
    try:
        import redis
        return redis.from_url(url, socket_connect_timeout=0.5, socket_timeout=2).ping()
    except Exception:
        return False


def init_cache(app):
    if app.config['REDIS_READY']:
        app.config['CACHE_TYPE'] = 'RedisCache'
        app.config['CACHE_REDIS_URL'] = app.config['REDIS_URL']
    else:
        app.config['CACHE_TYPE'] = 'SimpleCache'
    cache.init_app(app)


def init_celery(app):
    """With Redis, a worker runs the tasks. Without it the same tasks run at once, in the request that asked for them."""
    if app.config['REDIS_READY']:
        celery.conf.broker_url = app.config['REDIS_URL']
        celery.conf.result_backend = app.config['REDIS_URL']
    celery.conf.task_always_eager = not app.config['REDIS_READY']
    celery.conf.task_publish_retry = False
    celery.conf.broker_connection_retry_on_startup = True

    class FlaskTask(Task):
        def __call__(self, *args, **kwargs):
            with app.app_context():
                return self.run(*args, **kwargs)

    celery.Task = FlaskTask
    return celery
