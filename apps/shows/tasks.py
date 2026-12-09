from celery import shared_task
from django.core.management import call_command


@shared_task
def release_expired_holds():
    call_command("release_expired_holds")