from django.db import models
from django.utils.text import slugify
from django.db.models import Avg
import uuid
from django.core.cache import cache

# Create your models here.
class Category(models.Model):

    name = models.CharField(max_length=255)
    slug = models.SlugField(unique=True)

    parent = models.ForeignKey(
        "self",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="children"
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name
    
    def save(self, *args, **kwargs):
        # Invalidate cache when a category is updated or created
        cache.clear()
        return super().save(*args, **kwargs)
    
class Product(models.Model):

    name = models.CharField(max_length=255)
    slug = models.SlugField(unique=True, blank=True)
    description = models.TextField()
    price = models.DecimalField(max_digits=10, decimal_places=2)
    stock = models.PositiveIntegerField()  # ✅ FIXED
    category = models.ForeignKey(
        Category,
        on_delete=models.CASCADE,
        related_name="products"
    )

    image = models.ImageField(
        upload_to="product_images/",
        null=True,
        blank=True
    )

    is_active = models.BooleanField(default=True)  # ✅ IMPORTANT

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [
            models.Index(fields=["name"]),
            models.Index(fields=["price"]),
            models.Index(fields=["created_at"]),
        ]


    def save(self,*args, **kwargs):

        if not self.slug:
            base_slug = slugify(self.name)
            unique_slug = base_slug

            while Product.objects.filter(slug= unique_slug).exists():
                unique_slug = f"{base_slug}-{uuid.uuid4().hex[:6]}"
            
            self.slug = unique_slug
        # Invalidate cache when a product is updated or created
        cache.clear()

        super().save(*args, **kwargs)

    def __str__(self):
        return self.name
    
    # ⭐ Average Rating
    def average_rating(self):
        result = self.reviews.filter(is_active = True).aggregate(
            avg = Avg('rating')
        )
        return round(result["avg"],2) if result['avg'] else 0
    
    # ⭐ Total Reviews
    def review_count(self):
        return self.reviews.filter(is_active=True).count()