import os

from flask import Flask, jsonify, request, send_from_directory
from sqlalchemy.exc import DataError
from werkzeug.exceptions import HTTPException

from config import Config
from database import set_up_database
from extensions import db, init_cache, init_celery, jwt, mail, redis_answers
from routes.helpers import BadInput

FRONTEND = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'frontend', 'dist')

# The same rules are in vercel.json for the files Vercel serves by itself.
SECURITY_HEADERS = {
    'X-Content-Type-Options': 'nosniff',
    'X-Frame-Options': 'DENY',
    'Referrer-Policy': 'same-origin',
    'Permissions-Policy': 'camera=(), microphone=(), geolocation=()',
    'Content-Security-Policy': "default-src 'self'; img-src 'self' data:; style-src 'self' 'unsafe-inline'; "
                               "object-src 'none'; base-uri 'self'; form-action 'self'; frame-ancestors 'none'",
}


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    app.config['REDIS_READY'] = redis_answers(app.config['REDIS_URL'])

    db.init_app(app)
    jwt.init_app(app)
    mail.init_app(app)
    init_cache(app)
    # Before the routes: importing them creates the Celery tasks.
    init_celery(app)

    from routes.admin_routes import admin_bp
    from routes.auth_routes import auth_bp
    from routes.company_routes import company_bp
    from routes.file_routes import file_bp
    from routes.internal_routes import internal_bp
    from routes.student_routes import student_bp

    app.register_blueprint(auth_bp, url_prefix='/api/auth')
    app.register_blueprint(admin_bp, url_prefix='/api/admin')
    app.register_blueprint(student_bp, url_prefix='/api/student')
    app.register_blueprint(company_bp, url_prefix='/api/company')
    app.register_blueprint(file_bp, url_prefix='/api')
    app.register_blueprint(internal_bp, url_prefix='/api/internal')
    app.register_blueprint(internal_bp, url_prefix='/internal', name='internal_short')

    with app.app_context():
        set_up_database(app)

    register_errors(app)

    @app.after_request
    def protect(response):
        for name, value in SECURITY_HEADERS.items():
            response.headers.setdefault(name, value)
        if request.path.startswith(('/api/', '/internal/')):
            # Answers belong to one person and one moment. Nobody on the way may keep them.
            response.headers['Cache-Control'] = 'no-store'
        return response

    # On Vercel the built frontend is served without Flask. Here Flask does it, once `npm run build` has run.
    @app.route('/')
    @app.route('/<path:path>')
    def home(path='index.html'):
        if path.startswith(('api/', 'internal/')):
            return jsonify({'message': 'There is nothing at this address.'}), 404
        if not os.path.isfile(os.path.join(FRONTEND, 'index.html')):
            return jsonify({'message': 'Placement Portal V2 API is running!'}), 200
        if path.startswith('assets/') or os.path.isfile(os.path.join(FRONTEND, path)):
            return send_from_directory(FRONTEND, path)
        return send_from_directory(FRONTEND, 'index.html')

    return app


def register_errors(app):
    """The frontend reads JSON, so every error is JSON with a message a person can understand."""
    messages = {
        404: 'This is no longer here. It may have been removed.',
        405: 'That does not work at this address.',
        413: 'The file can have at most 2 MB.',
        415: 'Send JSON.',
        400: 'The request could not be read.',
    }

    @app.errorhandler(BadInput)
    def bad_input(error):
        db.session.rollback()
        return jsonify({'message': str(error)}), 400

    @app.errorhandler(DataError)
    @app.errorhandler(OverflowError)
    def out_of_range(_error):
        # The database refuses an id with twenty digits, for example.
        db.session.rollback()
        return jsonify({'message': messages[404]}), 404

    @app.errorhandler(HTTPException)
    def http_error(error):
        return jsonify({'message': messages.get(error.code, error.name)}), error.code

    @app.errorhandler(Exception)
    def crash(_error):
        app.logger.exception('Something broke at %s', request.path)
        db.session.rollback()
        return jsonify({'message': 'Something went wrong on our side. Please try again.'}), 500


app = create_app()

if __name__ == '__main__':
    app.run(debug=True, port=int(os.getenv('PORT', 5000)))
