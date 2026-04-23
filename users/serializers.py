import logging

from django.conf import settings
from django.contrib.auth.password_validation import validate_password
from django.core.mail import send_mail
from django.utils.encoding import force_bytes, force_str
from django.utils.http import urlsafe_base64_decode, urlsafe_base64_encode

from rest_framework import serializers
from rest_framework.exceptions import AuthenticationFailed
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer

from .models import User
from .tokens import email_verification_token, password_reset_token

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Registration
# ---------------------------------------------------------------------------

class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(
        write_only=True, required=True, validators=[validate_password]
    )
    password2 = serializers.CharField(write_only=True, required=True, label="Confirm Password")

    class Meta:
        model = User
        fields = ["email", "password", "password2", "role"]
        extra_kwargs = {"role": {"required": False}}

    def validate(self, attrs):
        if attrs["password"] != attrs["password2"]:
            raise serializers.ValidationError({"password": "Passwords do not match."})
        return attrs

    def create(self, validated_data):
        validated_data.pop("password2")
        user = User.objects.create_user(
            email=validated_data["email"],
            password=validated_data["password"],
            role=validated_data.get("role", "USER"),
        )
        self._send_verification_email(user)
        return user

    @staticmethod
    def _send_verification_email(user):
        try:
            uid = urlsafe_base64_encode(force_bytes(user.pk))
            token = email_verification_token.make_token(user)
            base_url = getattr(settings, "FRONTEND_URL", "http://127.0.0.1:8000")
            link = f"{base_url}/api/auth/verify/{uid}/{token}/"
            send_mail(
                subject="Verify your account",
                message=(
                    f"Hi,\n\n"
                    f"Thanks for registering. Click the link below to verify your email:\n\n"
                    f"{link}\n\n"
                    f"The link expires in 24 hours.\n\n"
                    f"If you did not register, please ignore this email."
                ),
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[user.email],
                fail_silently=False,
            )
        except Exception as exc:
            # Log but don't break registration; user can request a new link
            logger.error("Failed to send verification email to %s: %s", user.email, exc)


# ---------------------------------------------------------------------------
# Login (JWT)
# ---------------------------------------------------------------------------

class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):

    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)
        token["email"] = user.email
        token["role"] = user.role
        return token

    def validate(self, attrs):
        data = super().validate(attrs)

        if not self.user.is_active:
            raise AuthenticationFailed("This account has been deactivated.")
        if not self.user.is_verified:
            raise AuthenticationFailed(
                "Email not verified. Please check your inbox or request a new link."
            )

        data["user"] = {
            "id": str(self.user.id),
            "email": self.user.email,
            "role": self.user.role,
        }
        return data


# ---------------------------------------------------------------------------
# Profile
# ---------------------------------------------------------------------------

class UserProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ["id", "email", "role", "is_verified", "created_at", "last_login"]
        read_only_fields = fields


# ---------------------------------------------------------------------------
# Resend verification e-mail
# ---------------------------------------------------------------------------

class ResendVerificationSerializer(serializers.Serializer):
    email = serializers.EmailField()

    def validate_email(self, value):
        try:
            user = User.objects.get(email=value)
        except User.DoesNotExist:
            return value  # Silent — don't leak whether email exists

        if user.is_verified:
            raise serializers.ValidationError("This email address is already verified.")

        self._user = user
        return value

    def send(self):
        user = getattr(self, "_user", None)
        if not user:
            return  # Unknown email — do nothing silently
        RegisterSerializer._send_verification_email(user)


# ---------------------------------------------------------------------------
# Password reset — request
# ---------------------------------------------------------------------------

class PasswordResetRequestSerializer(serializers.Serializer):
    email = serializers.EmailField()

    def validate_email(self, value):
        try:
            self._user = User.objects.get(email=value)
        except User.DoesNotExist:
            self._user = None  # Silent — don't leak
        return value

    def send_reset_email(self):
        user = self._user
        if not user:
            return
        try:
            uid = urlsafe_base64_encode(force_bytes(user.pk))
            token = password_reset_token.make_token(user)
            base_url = getattr(settings, "FRONTEND_URL", "http://127.0.0.1:8000")
            link = f"{base_url}/api/auth/password-reset/confirm/{uid}/{token}/"
            send_mail(
                subject="Reset your password",
                message=(
                    f"Hi,\n\n"
                    f"We received a password reset request for your account.\n\n"
                    f"Click below to set a new password:\n\n"
                    f"{link}\n\n"
                    f"This link expires in 1 hour.\n\n"
                    f"If you did not request this, ignore the email."
                ),
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[user.email],
                fail_silently=False,
            )
        except Exception as exc:
            logger.error("Failed to send password reset email to %s: %s", user.email, exc)


# ---------------------------------------------------------------------------
# Password reset — confirm
# ---------------------------------------------------------------------------

class PasswordResetConfirmSerializer(serializers.Serializer):
    uid = serializers.CharField()
    token = serializers.CharField()
    new_password = serializers.CharField(write_only=True, validators=[validate_password])
    new_password2 = serializers.CharField(write_only=True, label="Confirm New Password")

    def validate(self, attrs):
        if attrs["new_password"] != attrs["new_password2"]:
            raise serializers.ValidationError({"new_password": "Passwords do not match."})
        try:
            user_id = force_str(urlsafe_base64_decode(attrs["uid"]))
            user = User.objects.get(pk=user_id)
        except (User.DoesNotExist, ValueError, TypeError):
            raise serializers.ValidationError({"uid": "Invalid reset link."})

        if not password_reset_token.check_token(user, attrs["token"]):
            raise serializers.ValidationError({"token": "Reset link is invalid or has expired."})

        self._user = user
        return attrs

    def save(self):
        self._user.set_password(self.validated_data["new_password"])
        self._user.save(update_fields=["password", "updated_at"])
        return self._user


# ---------------------------------------------------------------------------
# Change password (authenticated)
# ---------------------------------------------------------------------------

class ChangePasswordSerializer(serializers.Serializer):
    old_password = serializers.CharField(write_only=True)
    new_password = serializers.CharField(write_only=True, validators=[validate_password])
    new_password2 = serializers.CharField(write_only=True, label="Confirm New Password")

    def validate_old_password(self, value):
        if not self.context["request"].user.check_password(value):
            raise serializers.ValidationError("Current password is incorrect.")
        return value

    def validate(self, attrs):
        if attrs["new_password"] != attrs["new_password2"]:
            raise serializers.ValidationError({"new_password": "Passwords do not match."})
        if attrs["old_password"] == attrs["new_password"]:
            raise serializers.ValidationError(
                {"new_password": "New password must differ from the current password."}
            )
        return attrs

    def save(self):
        user = self.context["request"].user
        user.set_password(self.validated_data["new_password"])
        user.save(update_fields=["password", "updated_at"])
        return user