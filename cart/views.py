from django.shortcuts import render
from rest_framework.views import APIView
from rest_framework import generics
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from .models import Cart, CartItem
from .serializers import AddToCartSerializer,CartSerializer
from products.models import Product


# Create your views here.
class AddToCartView(APIView):

    permission_classes = [IsAuthenticated]

    def post(self,request):
        serializer = AddToCartSerializer(data = request.data)
        serializer.is_valid(raise_exception=True)
        
        product_id = serializer.validated_data['product_id']
        quantity = serializer.validated_data['quantity']

        product = Product.objects.get(id = product_id)

        cart ,created = Cart.objects.get_or_create(user = request.user)

        cartitem , created = CartItem.objects.get_or_create(
            cart = cart,
            product = product
        )

        if not created:
            cartitem.quantity += quantity
        else:
            cartitem.quantity = quantity

        cartitem.save()

        return Response({"message": "Product added to cart"})
    

class CartView(APIView):

    permission_classes = [IsAuthenticated]

    def get(self,request):

        cart , created = Cart.objects.get_or_create(user= request.user)
        serializer = CartSerializer(cart)

        return Response(serializer.data)
    
class RemoveFromCartView(APIView):

    permission_classes = [IsAuthenticated]

    def post(self,request):

        product_id = request.data.get('product_id')
        cart = Cart.objects.get(user= request.user)

        CartItem.objects.filter(
            cart= cart,
            product_id = product_id,
        ).delete()

        return Response({"message": "Product removed"})