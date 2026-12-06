from flask_mail import Message
from app.extensions import mail
from flask import render_template

def send_email(to,subject, body):
    try:
        msg = Message(subject=subject, recipients=[to], html=body)
        mail.send(msg)
        return True

    except Exception as e:
        print(f"Error sending email: {e}")
        return False


def send_verification_email(email,verification_url):
    try:
        html = render_template(
            'emails/verify_email.html',
            verification_url=verification_url
        )

        msg = Message(
            subject="Verify Your Email Address",
            recipients=[email],
            html=html
        )

        mail.send(msg)
        return True

    except Exception as e:
        print(f"Error sending verification email: {e}")
        return False