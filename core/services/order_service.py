from django.db import transaction
from cart.models import Cart
from orders.models import Order,OrderItem
from orders.tasks import send_order_confirmation_email
class OrderService:

    @staticmethod
    @transaction.atomic
    def create_order(user):
        
        cart = Cart.objects.get(user = user)
        cart_item = cart.items.select_related("product")
        
        if not cart_item.exists():
            raise Exception("Cart is empty")
        
        order = Order.objects.create(
            user= user,
            total_price = 0
        )

        total_price = 0
        
        for item in cart_item:
            product = item.product

            if item.quantity > product.stock:
                raise Exception("Product out of stock")

            product.stock -= item.quantity
            product.save()

            subtotal = product.price * item.quantity

            OrderItem.objects.create(
                order=order,
                product=product,
                quantity=item.quantity,
                price=product.price
            )

            total_price += subtotal

        order.total_price = total_price
        order.save()

        cart.items.all().delete()

        # async email
        send_order_confirmation_email.delay(user.email, order.id)


        return order