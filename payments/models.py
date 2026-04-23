from django.db import models
from orders.models import Order

# Create your models here.
class Payment(models.Model):

    STATUS_CHOICES = [
        ("PENDING","Pending"),
        ("SUCCESS","Success"),
        ("FAILED","Failed")
    ]

    order = models.OneToOneField(Order,  on_delete=models.CASCADE)
    payment_intent = models.CharField(max_length=255)
    amount = models.DecimalField( max_digits=10, decimal_places=2)
    status = models.CharField(choices=STATUS_CHOICES, max_length=20, default="PENDING")
    created_at = models.DateTimeField(auto_now_add=True)