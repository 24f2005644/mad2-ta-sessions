from celery import Celery
from celery.schedules import crontab
celery = Celery(
    'my_app',
    broker='redis://localhost:6379/0',
    backend='redis://localhost:6379/1',
    include=['tasks', 'mail_task']
)


# celery.conf.task_track_started = True
celery.conf.timezone = 'Asia/Kolkata'

# Celery Beat: a scheduler that puts tasks on the queue at fixed times.
# Beat only SCHEDULES; the worker still does the actual work.
# Run it as a separate process:  celery -A celery_app beat --loglevel=info
celery.conf.beat_schedule = {
    'digest-every-30-seconds': {
        'task': 'mail_task.send_email',
        'schedule': 30.0,
        'args': ('student@example.com', 'Your digest', 'This email is sent by Celery Beat every 30 seconds.'),
    },
    'daily-report-9am': {
        'task': 'mail_task.send_email',
        'schedule': crontab(hour=22, minute=0),  # real-world style: every day at 9:00 AM
        'args': ('admin@example.com', 'Daily report', 'Good morning! Here is your daily report.'),
    },
}

