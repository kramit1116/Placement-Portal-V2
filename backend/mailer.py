import socket
from datetime import timedelta

from flask import current_app
from flask_mail import Message

from clock import utc_now
from extensions import db, mail
from models import OutboxMail

KEEP_MAIL_DAYS = 60


def send_mail(recipient, subject, body=None, html=None):
    """Write the message to the outbox, and send it as well when real mail settings are present."""
    record = OutboxMail(recipient=recipient, subject=subject[:200], body=body, html=html, status='held')
    if current_app.config['MAIL_LIVE']:
        before = socket.getdefaulttimeout()
        socket.setdefaulttimeout(20)  # a mail server that does not answer must not hold the request
        try:
            mail.send(Message(subject=subject, recipients=[recipient], body=body, html=html))
            record.status = 'sent'
        except Exception:
            current_app.logger.exception('A mail could not be sent')
            record.status = 'failed'
        finally:
            socket.setdefaulttimeout(before)
    db.session.add(record)
    return record


def delete_old_mail():
    OutboxMail.query.filter(OutboxMail.created_at < utc_now() - timedelta(days=KEEP_MAIL_DAYS)).delete()
