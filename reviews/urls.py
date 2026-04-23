from django.urls import path
from .views import CreateReviewView, ProductReviewListView

urlpatterns = [

    path("reviews/", CreateReviewView.as_view()),
    path("products/<int:product_id>/reviews/", ProductReviewListView.as_view()),
]

