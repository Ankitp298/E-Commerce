from django.db import models
from users.models import User
from products.models import Product

# Create your models here.
class Review(models.Model):
    user = models.ForeignKey(User,on_delete=models.CASCADE)
    product = models.ForeignKey(Product, related_name='reviews', on_delete=models.CASCADE)
    rating = models.PositiveSmallIntegerField()  # better than IntegerField
    comment = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)  # moderation support

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("user", "product")

    def __str__(self):
        return f"{self.user} - {self.product}"