from rest_framework import serializers
from .models import OrderItem,Order
from products.serializers import ProductSerializer

class OrderItemSerializer(serializers.ModelSerializer):
    product = ProductSerializer(read_only = True)

    class Meta:
        model = OrderItem
        fields = ['id','product','quantity','price']

class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many= True)

    class Meta:
        model = Order
        fields = ['id','status','total_price','items','created_at']