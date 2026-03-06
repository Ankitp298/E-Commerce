from rest_framework import serializers
from products.serializers import ProductSerializer
from .models import Cart,CartItem

class CartItemSerializer(serializers.ModelSerializer):

    product = ProductSerializer(read_only= True)

    class Meta:
        model= CartItem
        fields = ['id', 'product', 'quantity']

class CartSerializer(serializers.ModelSerializer):

    items = CartItemSerializer(many = True)

    class Meta:
        model = Cart
        fields= ['id','user','items']

class AddToCartSerializer(serializers.Serializer):

    product_id = serializers.IntegerField()
    quantity = serializers.IntegerField(default=1)