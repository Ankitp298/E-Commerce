from django.shortcuts import render
from reviews.models import Review
from reviews.serializers import ReviewSerializer
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework import status

# Create your views here.

class CreateReviewView(APIView):

    permission_classes = [IsAuthenticated]

    def post(self, request):

        serializer = ReviewSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        review, created = Review.objects.update_or_create(
            user=request.user,
            product_id=serializer.validated_data["product"].id,
            defaults={
                "rating": serializer.validated_data["rating"],
                "comment": serializer.validated_data.get("comment", "")
            }   
        )

        return Response({
                "message": "Review created" if created else "Review updated"
            },
            status=status.HTTP_200_OK)
    
class ProductReviewListView(APIView):

    def get(self, request, product_id):

        reviews = Review.objects.filter(
            product_id=product_id,
            is_active=True).select_related("user")
        serializer = ReviewSerializer(reviews, many=True)

        return Response(serializer.data)