from django.shortcuts import render

def home(request):
    return render(request, "user/home.html")

def product_detail(request, slug):
    return render(request, "user/product_detail.html")

def cart_page(request):
    return render(request, "user/cart.html")

def login(request):
    return render(request, "user/login.html")

def register(request):
    return render(request, "user/register.html")