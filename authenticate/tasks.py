
from celery import shared_task

from utils.encryption_helper import EncryptorHelper
from utils.sending_email_service import OTPService


@shared_task
def send_email(email, purpose, code):
    int = OTPService.sendOTPByEmail(
                purpose= purpose,
                email =email ,
                code= code)
    return int