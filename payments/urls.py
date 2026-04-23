from django.urls import path
from .views import CreateCheckoutSession,StripeWebhook

urlpatterns = [
    path('payments/checkout/',CreateCheckoutSession.as_view()),
    path('payments/webhook/',StripeWebhook.as_view()),
]
