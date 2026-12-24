import hmac

from flask import Blueprint, current_app, jsonify, request
from sqlalchemy.exc import IntegrityError

from clock import to_ist, utc_now
from extensions import db
from models import JobRun
from tasks import send_daily_reminders, send_monthly_report

internal_bp = Blueprint('internal', __name__)


@internal_bp.before_request
def only_the_scheduler():
    secret = current_app.config['CRON_SECRET']
    given = request.headers.get('Authorization', '')
    if not secret or not hmac.compare_digest(given.encode(), f'Bearer {secret}'.encode()):
        return jsonify({'message': 'Not allowed'}), 401


def once(name, day, job):
    """Run a job if it has not run on this day. The host may call twice, even at the same moment."""
    db.session.add(JobRun(name=name, day=day))
    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return 'already done today'
    try:
        return job()
    except Exception:
        current_app.logger.exception('The job %s failed', name)
        db.session.rollback()
        JobRun.query.filter_by(name=name, day=day).delete()
        db.session.commit()
        return 'failed'


@internal_bp.route('/daily', methods=['GET'])
def daily():
    """The free plan starts one job a day, so this one decides what is due. The day is the Indian day."""
    today = to_ist(utc_now())
    day, month = today.strftime('%Y-%m-%d'), today.strftime('%Y-%m')
    results = {}
    if current_app.config['DEMO']:
        from demo import reset_demo
        # The new sample data brings its reminders and its report with it.
        results['reset_demo'] = once('reset_demo', day, reset_demo)
    else:
        results['daily_reminders'] = once('daily_reminders', day, lambda: send_daily_reminders())
        if today.day >= current_app.config['REPORT_DAY']:
            # Once a month. If it fails on its day, the next day tries again.
            results['monthly_report'] = once('monthly_report', month, lambda: send_monthly_report())
    return jsonify(results), 500 if 'failed' in results.values() else 200


@internal_bp.route('/reset-demo', methods=['GET'])
def reset_demo_now():
    from demo import reset_demo

    if not current_app.config['DEMO']:
        return jsonify({'message': 'The demo is switched off.'}), 404
    return jsonify({'message': reset_demo()})
