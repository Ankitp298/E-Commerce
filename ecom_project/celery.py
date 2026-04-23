import os
from celery import Celery

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "ecom_project.settings")

app = Celery("ecom_project")

app.config_from_object("django.conf:settings", namespace="CELERY")

app.autodiscover_tasks()