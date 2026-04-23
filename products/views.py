from django.shortcuts import render, get_object_or_404
from .models import Category,Product
from .serializers import ProductSerializer,CategorySerializer
from rest_framework import generics
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter, OrderingFilter
from django.db.models.query import Q
from django.db.models import Avg
from django.core.cache import cache
from rest_framework.response import Response


from rest_framework.permissions import IsAuthenticated
from core.permissions import IsAdminRole,IsCustomer

class AdminProductCreateView(generics.CreateAPIView):
    queryset = Product.objects.all()
    serializer_class = ProductSerializer

    permission_classes = [IsAuthenticated , IsAdminRole]




# Create your views here.
def get_all_subcategories(category):
    subcategories = [category]
    for child in category.children.all():
        subcategories += get_all_subcategories(child)
    return subcategories


# class ProductListView(generics.ListAPIView):
#     serializer_class = ProductSerializer

#     def get_queryset(self):

#         cache_key = f"product_list_{self.request.get_full_path()}"

#         cached_data = cache.get(cache_key)

#         if cached_data:
#             return cached_data

#         queryset = Product.objects.select_related("category").prefetch_related('reviews')

#         # Query Params
#         search = self.request.query_params.get("search")
#         category = self.request.query_params.get("category")
#         min_price = self.request.query_params.get('min_price')
#         max_price = self.request.query_params.get('max_price')
#         ordering = self.request.query_params.get('ordering')

#         # search
#         if search:
#             queryset = queryset.filter(
#                 Q(name__icontains= search) |
#                 Q(description__icontains =search)
#             )
#         # category
#         if category:
#             cat = get_object_or_404(Category , id = category)
#             categories = get_all_subcategories(cat)
#             queryset = queryset.filter(category__in=categories)
        
#         # price
#         if min_price:
#             queryset = queryset.filter(price__gte=min_price)
        
#         if max_price:
#             queryset = queryset.filter(price__lte=max_price)

#         # 🔃 Safe ordering
#         allowed_ordering = ["price", "-price", "created_at", "-created_at"]

#         #Sorting
#         if ordering in allowed_ordering:
#             queryset = queryset.order_by(ordering)

#         if ordering == 'rating':
#             queryset = queryset.annotate(
#                 avg_rating = Avg('reviews__rating')
#             ).order_by('-avg_rating')
            
#         # Cache the queryset data (consider caching serialized data for performance)
#         # cache.set(cache_key,queryset,timeout=60*5)
#         cached_data = ProductSerializer(queryset,many=True).data
#         cache.set(cache_key , cached_data , timeout= 60*5) # 5 minutes cache timeout

#         return cached_data

#     filter_backends = [
#         DjangoFilterBackend,
#         SearchFilter,
#         OrderingFilter,
#     ]

#     filterset_fields = ["category"]
#     search_fields = ['name','description']
#     ordering_fields = ['price', 'created_at']

class ProductListView(generics.ListAPIView):
    serializer_class = ProductSerializer

    def get_queryset(self):

        queryset = Product.objects.select_related("category").prefetch_related('reviews')

        search = self.request.query_params.get("search")
        category = self.request.query_params.get("category")
        min_price = self.request.query_params.get('min_price')
        max_price = self.request.query_params.get('max_price')
        ordering = self.request.query_params.get('ordering')

        if search:
            queryset = queryset.filter(
                Q(name__icontains=search) |
                Q(description__icontains=search)
            )

        if category:
            cat = get_object_or_404(Category, id=category)
            categories = get_all_subcategories(cat)
            queryset = queryset.filter(category__in=categories)

        if min_price:
            queryset = queryset.filter(price__gte=min_price)

        if max_price:
            queryset = queryset.filter(price__lte=max_price)

        if ordering == "rating":
            queryset = queryset.annotate(
                avg_rating=Avg("reviews__rating")
            ).order_by("-avg_rating")

        elif ordering in ["price", "-price", "created_at", "-created_at"]:
            queryset = queryset.order_by(ordering)

        return queryset
    
    def list(self, request, *args, **kwargs):
        cache_key = f"product_list_{request.get_full_path()}"
        cached_data = cache.get(cache_key)

        if cached_data:
            return Response(cached_data)

        response = super().list(request, *args, **kwargs)

        cache.set(cache_key, response.data, 300)

        return response


class ProductDetailView(generics.RetrieveAPIView):
    queryset = Product.objects.select_related('category').prefetch_related('reviews')
    serializer_class = ProductSerializer
    lookup_field = "slug"

    def get(self, request,slug, *args, **kwargs):
        # Construct cache key based on the product slug
        cache_key = f"product_{slug}"
        cached_product = cache.get(cache_key)

        if cached_product:
            return Response(cached_product) # Return cached product if available

        # Query for the product based on the slug
        product = Product.objects.filter(slug=slug).select_related('category').first()

        if product:
            # Serialize the product data
            serialized_product = ProductSerializer(product).data
            # Cache the product details for 10 minutes
            cache.set(cache_key, serialized_product , timeout= 60*10)  # 10 minutes timeout
            return Response(serialized_product)

        return Response({"detail": "Not found"}, status=404)

from rest_framework.response import Response

class CategoryListView(generics.ListAPIView):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer

    def list(self, request, *args, **kwargs):

        cache_key = "categories"
        cached_data = cache.get(cache_key)

        if cached_data:
            return Response(cached_data)   # ✅ correct

        queryset = self.get_queryset()
        serializer = self.get_serializer(queryset, many=True)

        cache.set(cache_key, serializer.data, timeout=60*10)

        return Response(serializer.data)

class TopRatedProductsView(generics.ListAPIView):

    serializer_class = ProductSerializer

    def get_queryset(self):
        return Product.objects.annotate(
            avg_rating=Avg("reviews__rating")
        ).order_by("-avg_rating")[:10]