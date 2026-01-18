from celery import Celery
from src.mail import create_message, mail

from asgiref.sync import async_to_sync

celery_app = Celery()

celery_app.config_from_object('src.config')

@celery_app.task # Celery tasks are not async functions, so we need to use the @celery_app.task decorator to make them async.
def send_email(recipients: list[str], subject: str, body: str):
    message = create_message(recipients=recipients, subject=subject, body=body)
    async_to_sync(mail.send_message)(message)