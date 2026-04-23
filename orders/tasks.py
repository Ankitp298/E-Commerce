from celery import shared_task
from django.core.mail import EmailMultiAlternatives
from django.conf import settings
from django.template.loader import render_to_string

@shared_task(bind=True, autoretry_for=(Exception,),retry_backoff=True,retry_kwargs={'max_retries':3})
def send_order_confirmation_email(self,user_email ,order_id ):

    subject="Order Confirmation"

    html_context = render_to_string(
        "emails/order_confirmation.html",
        {
            'user_email':user_email,
            'order_id':order_id
        }
    )

    email = EmailMultiAlternatives(
        subject=subject,
        body="Your order has been placed",
        from_email=settings.DEFAULT_FROM_EMAIL,
        to=[user_email],
    )

    email.attach_alternative(html_context,'text/html')
    email.send()