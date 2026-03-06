from django.shortcuts import render
from rest_framework import generics
from rest_framework.views import APIView
from .models import User
from .serializers import RegisterSerializer
from django.utils.http import urlsafe_base64_decode
from django.http import HttpResponse
from .tokens import email_varificaion_token
from .models import User

# Create your views here.

class RegisterView(generics.CreateAPIView):
    queryset = User.objects.all()
    serializer_class = RegisterSerializer


class VerifyEmailView(APIView):

    def get(self, request , uid ,token):

        try:
            user_id = urlsafe_base64_decode(uid).decode()
            user = User.objects.get(id = user_id)
        except Exception as e:
            print("Error when Varifing the email !! ",e)
            return HttpResponse("Invalid Verification link !!")
        
        if email_varificaion_token.check_token(user,token):

            user.is_verified = True
            user.save()

            return HttpResponse("Email is Verified Sucessfully !!! ")
        return HttpResponse("Verification link is Invalid !!!")
    

from rest_framework_simplejwt.views import TokenObtainPairView
from .serializers import CustomTokenObtainPairSerializer

class Loginview(TokenObtainPairView):
    serializer_class = CustomTokenObtainPairSerializer