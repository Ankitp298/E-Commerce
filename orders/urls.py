from django.urls import path
from .views import CreateOrderView,OrderDetailView,OrderListView

urlpatterns = [
    path('order/create/',CreateOrderView.as_view()),
    path('order/',OrderListView.as_view()),
    path('order/<int:order_id>/',OrderDetailView.as_view()),
]
