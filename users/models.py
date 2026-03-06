from django.db import models
from django.contrib.auth.base_user import BaseUserManager
from django.contrib.auth.models import AbstractBaseUser,PermissionsMixin


# Create your models here.
class UserManager(BaseUserManager):

    def create_user(self,email,password=None, role='USER'):
        if not email:
            raise ValueError("User must have email !!")
        
        email = self.normalize_email(email)

        user = self.model(
            email = email,
            role = role
        )
        
        user.set_password(password)
        user.save(using=self._db)

        return user
    
    def create_superuser(self,email,password):

        user = self.create_user(
            email=email,
            password=password,
            role="ADMIN"
        )
        user.is_staff = True
        user.is_superuser = True

        user.save(using=self._db)

        return user
    
class User(AbstractBaseUser,PermissionsMixin):

    ROLE_CHOISE = (
        ("ADMIN", "Admin"),
        ("USER" , "User")
    )

    email = models.EmailField(max_length=254,unique=True)
    role = models.CharField(choices=ROLE_CHOISE,max_length=10,default="USER")

    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)
    is_verified = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)
    last_login = models.DateTimeField(null= True,blank=True)

    objects = UserManager()

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = []

    def __str__(self):
        return self.email