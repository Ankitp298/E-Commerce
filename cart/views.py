from django.shortcuts import render
from rest_framework.views import APIView
from rest_framework import generics
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from .models import Cart, CartItem
from .serializers import AddToCartSerializer,CartSerializer
from products.models import Product
from core.permissions import IsCustomer


# Create your views here.
class AddToCartView(APIView):

    permission_classes = [IsAuthenticated]

    def post(self,request):
        serializer = AddToCartSerializer(data = request.data)
        serializer.is_valid(raise_exception=True)
        
        product_id = serializer.validated_data['product_id']
        quantity = serializer.validated_data['quantity']

        try:
            product = Product.objects.get(id=product_id)
        except Product.DoesNotExist:
            return Response({"error": "Product not found"}, status=404)


        cart ,created = Cart.objects.get_or_create(user = request.user)

        cartitem , created = CartItem.objects.get_or_create(
            cart = cart,
            product = product
        )

        if not created:
            new_quantity = cartitem.quantity + quantity
        else:
            new_quantity = quantity
        
        if new_quantity  > product.stock:
            return Response(
                {"error": "Requested quantity exceeds available stock"},
                status=status.HTTP_400_BAD_REQUEST
                )
        cartitem.quantity = new_quantity
        cartitem.save()

        return Response({"message": "Product added to cart"})
    

class CartView(APIView):

    permission_classes = [IsAuthenticated, IsCustomer]

    def get(self,request):

        cart , created = Cart.objects.get_or_create(user= request.user)
        serializer = CartSerializer(cart)

        return Response(serializer.data)
    

class UpdateCartItemView(APIView):
    permission_classes = [IsAuthenticated]

    def patch(self, request, pk):
        try:
            item = CartItem.objects.select_related("product").get(
                pk = pk,
                cart__user = request.user
            )
        except CartItem.DoesNotExist:
            return Response({"error": "Item not found"},status=status.HTTP_404_NOT_FOUND)

        quantity = request.data.get("quantity")

        if quantity is None:
            return Response({'error':'Quantity is required'},status=status.HTTP_400_BAD_REQUEST)
        
        try:
            quantity = int(quantity)
        except ValueError:
            return Response({'error': "Invalid quantity"}, status=status.HTTP_400_BAD_REQUEST)
        
        # Remove if <=0
        if quantity <= 0:
            item.delete()
            return Response({"message":"Item Removed"})
        
        if quantity > item.product.stock:
            return Response({"error":"Exceed available stock"}, status= status.HTTP_400_BAD_REQUEST)

        item.quantity = quantity
        item.save()

        return Response({"message":"Quantity updated"})

class RemoveFromCartView(APIView):

    permission_classes = [IsAuthenticated]

    def delete(self,request,pk):
        try:
            item = CartItem.objects.get(
                pk=pk,
                cart__user = request.user
            )
        except CartItem.DoesNotExist:
            return Response({"error":"Item not found"},status=status.HTTP_404_NOT_FOUND)

        item.delete()
        return Response({"message": "Product removed"})