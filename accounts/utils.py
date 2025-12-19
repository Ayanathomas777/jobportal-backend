# # accounts/utils.py
# from django.core.mail import send_mail
# from django.conf import settings

# def send_otp_email(to_email: str, code: str, first_name: str, subject: str = "Your JobPortal OTP Code"):
#     message = (
#         f"Hello {first_name},\n\n"
#         f"Your OTP is: {code}\n"
#         f"It will expire in 10 minutes.\n\n"

#     )

#     send_mail(subject, message, settings.DEFAULT_FROM_EMAIL, [to_email], fail_silently=False)


# accounts/utils.py
import random
from django.core.mail import send_mail
from django.conf import settings

def generate_otp():
    """Return 6-digit OTP string."""
    return f"{random.randint(0, 999999):06d}"

def send_otp_email(to_email: str, code: str, first_name: str, subject: str = "Your JobPortal OTP Code"):
    """
    Send OTP email.
    Args order: (to_email, code, first_name)
    """
    message = (
        f"Hello {first_name},\n\n"
        f"Your OTP is: {code}\n"
        f"It will expire in 10 minutes.\n\n"
        f"If you didn't request this, please ignore this message."
    )
    # fail_silently=False so errors surface during dev
    send_mail(subject, message, settings.DEFAULT_FROM_EMAIL, [to_email], fail_silently=False)
