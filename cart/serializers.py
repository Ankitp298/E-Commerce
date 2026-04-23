from rest_framework import serializers
from products.serializers import ProductSerializer
from .models import Cart,CartItem

class CartItemSerializer(serializers.ModelSerializer):

    product = ProductSerializer(read_only= True)
    subtotal = serializers.SerializerMethodField()

    class Meta:
        model= CartItem
        fields = ['id', 'product', 'quantity','subtotal']
    
    def get_subtotal(self,obj):
        return obj.subtotal()

class CartSerializer(serializers.ModelSerializer):

    items = CartItemSerializer(many = True)
    total = serializers.SerializerMethodField()

    class Meta:
        model = Cart
        fields= ['id','items', 'total']

    def get_total(self,obj):
        return obj.total()
    

class AddToCartSerializer(serializers.Serializer):

    product_id = serializers.IntegerField()
    quantity = serializers.IntegerField(default=1)