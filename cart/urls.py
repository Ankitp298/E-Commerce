from django.urls import path
from .views import AddToCartView,CartView,RemoveFromCartView,UpdateCartItemView

urlpatterns = [
    path('cart/',CartView.as_view()),
    path('cart/add/',AddToCartView.as_view()),
    path("cart/item/<int:pk>/", UpdateCartItemView.as_view()),
    path("cart/item/<int:pk>/delete/", RemoveFromCartView.as_view()),
]
