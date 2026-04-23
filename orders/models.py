from django.db import models
from django.conf import settings
from products.models import Product

# Create your models here.

User = settings.AUTH_USER_MODEL

class Order(models.Model):
    status_choices = [
        ("PENDING","Pending"),
        ("PAID","Paid"),
        ("SHIPPED","Shipped"),
        ("DELIVERED","Delivered"),
        ("CANCELLED","CanCelled"),
    ]

    user = models.ForeignKey(User, related_name='orders', on_delete=models.CASCADE)
    total_price = models.DecimalField( max_digits=10, decimal_places=2)
    status = models.CharField(choices=status_choices,default="PENDING",max_length=20)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Order {self.id}"
    
class OrderItem(models.Model):
    order = models.ForeignKey(Order, related_name="items", on_delete=models.CASCADE)
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField()
    price = models.DecimalField(max_digits=10, decimal_places=2)

    def get_subtotal(self):
        return self.price * self.quantity