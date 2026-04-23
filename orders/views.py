from django.shortcuts import render
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from django.db import transaction

from core.permissions import IsCustomer
from .models import Order,OrderItem
from cart.models import Cart
from .serializers import OrderSerializer
from core.services.order_service import OrderService
# Create your views here.

class CreateOrderView(APIView):

    permission_classes = [IsAuthenticated, IsCustomer]

    @transaction.atomic
    def post(self,request):
        
        # cart = Cart.objects.get(user = request.user)

        # cart_items =cart.items.select_related('product')

        # if not cart_items.exists():
        #     return Response({"error": "Cart is empty"}, status=400)
        
        # total_price = 0

        # order = Order.objects.create(
        #     user = request.user,
        #     total_price= 0
        # )

        # for item in cart_items:

        #     product = item.product

        #     if item.quantity > product.stock:
        #         return Exception("Product out of stock")
            
        #     product.stock -= item.quantity
        #     product.save()
            
        #     subtotal = product.price * item.quantity

        #     OrderItem.objects.create(
        #         order = order,
        #         product = product,
        #         quantity = item.quantity,
        #         price = product.price
        #     )
        #     total_price += subtotal

        # order.total_price = total_price
        # order.save()

        # cart.items.all().delete()

        order = OrderService.create_order(request.user) # funcation in services called 


        return Response({
            "message": "Order created successfully",
            "order_id": order.id
        })
    
class OrderListView(APIView):

    permission_classes = [IsAuthenticated, IsCustomer]

    def get(self,request):
        orders = Order.objects.filter(user= request.user)
        serializer = OrderSerializer(orders,many= True)

        return Response(serializer.data)
    
class OrderDetailView(APIView):

    permission_classes = [IsAuthenticated, IsCustomer]
    
    def get(self,request,order_id):

        orders = Order.objects.get(id = order_id,user =request.user)
        serializer = OrderSerializer(orders)

        return Response(serializer.data)