from rest_framework import serializers
from .models import User
from django.conf import settings
from django.core.mail import send_mail
from django.urls import reverse
from django.utils.encoding import force_bytes
from django.utils.http import urlsafe_base64_encode
from .tokens import email_varificaion_token

class RegisterSerializer(serializers.ModelSerializer):

    class Meta:
        model = User
        fields = ['email','password','role']

        extra_kwargs = {
            "password": {"write_only": True}
        }

    def create(self, validated_data):

        user = User.objects.create_user(
            email = validated_data['email'],
            password = validated_data['password'],
            role = validated_data.get("role","USER")
        )

        uid = urlsafe_base64_encode(force_bytes(user.id))
        token = email_varificaion_token.make_token(user)

        verification_link = f"http://127.0.0.1:8000/api/auth/varify/{uid}/{token}/"

        send_mail(
            'Varify your account',
            f"Click on link to verify the email : {verification_link}",
            settings.DEFAULT_FROM_EMAIL,
            [user.email],
        )

        return user
    

from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from rest_framework.exceptions import AuthenticationFailed

class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):

    def validate(self, attrs):
        data = super().validate(attrs)
        
        if not self.user.is_verified:
            raise AuthenticationFailed("Email is not Verified !!! ")
        
        return data