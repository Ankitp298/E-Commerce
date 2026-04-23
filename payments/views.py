import stripe
from django.shortcuts import render
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from django.conf import settings
from orders.models import Order
from .models import Payment
# Create your views here.

stripe.api_key = settings.STRIPE_SECRET_KEY

class CreateCheckoutSession(APIView):

    permission_classes = [IsAuthenticated]

    def post(self,request):

        order_id = request.data.get('order_id')
        order = Order.objects.get(id = order_id, user = request.user)

        payment_intent = stripe.PaymentIntent.create(
            amount= int(order.total_price * 100),
            currency= "usd"
        )

        Payment.objects.create(
            order = order,
            payment_intent = payment_intent,
            amount = order.total_price,
        )

        return Response({
            "client_secret": payment_intent.client_secret
        })
    
class StripeWebhook(APIView):

    def post(self,request):

        payload = request.body
        sig_header = request.META.get('HTTPS_STRIPE_SIGNATURE')

        event = stripe.Webhook.construct_event(
            payload,
            sig_header,
            settings.STRIPE_WEBHOOK_SECRET
        )

        if event['type'] == "payment_intent.successed":

            payment_intent = event['data']['object']['id']
            
            payment = Payment.objects.get(
                payment_intent = payment_intent,
            )
            payment.status = "SUCCESS"
            payment.save()

            order = payment.order
            order.status = "PAID"
            order.save()

            return Response({"status":"Success"})