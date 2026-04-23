from django.urls import path
from frontend_views import *

urlpatterns = [
    path('', home, name="home"),
    path('products/<slug:slug>/', product_detail, name="product_detail"),
    path('cart/', cart_page, name="cart"),
    path('login/', login, name="login-user"),
    path('register/', register, name="register-user"),
]