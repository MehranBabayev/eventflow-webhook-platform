from django.core.exceptions import ValidationError as DjangoValidationError
from rest_framework import generics, serializers, status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle

from apps.users.api.serializers import (
    ChangePasswordSerializer,
    CurrentUserSerializer,
    ForgotPasswordSerializer,
    LogoutSerializer,
    RegistrationSerializer,
    ResetPasswordSerializer,
)
from apps.users.services.password_service import (
    InvalidCurrentPassword,
    InvalidPasswordResetToken,
    SamePasswordError,
    change_user_password,
    request_password_reset,
    reset_user_password,
)
from apps.users.services.registration_service import (
    EmailAlreadyExists,
    register_user,
)
from apps.users.services.token_service import (
    InvalidRefreshToken,
    logout_user,
)


class RegistrationView(generics.CreateAPIView):
    serializer_class = RegistrationSerializer
    permission_classes = [AllowAny]

    def perform_create(self, serializer):
        data = serializer.validated_data

        try:
            user = register_user(
                email=data["email"],
                password=data["password"],
                first_name=data["first_name"],
                last_name=data["last_name"],
            )
        except EmailAlreadyExists as exc:
            raise serializers.ValidationError({
                "email": "A user with this email address already exists.",
            }) from exc
        except DjangoValidationError as exc:
            messages = getattr(exc, "message_dict", None)
            if messages:
                raise serializers.ValidationError(messages) from exc
            raise serializers.ValidationError({
                "password": exc.messages,
            }) from exc

        serializer.instance = user


class CurrentUserView(generics.RetrieveAPIView):
    serializer_class = CurrentUserSerializer
    permission_classes = [IsAuthenticated]

    def get_object(self):
        return self.request.user


class ChangePasswordView(generics.GenericAPIView):
    serializer_class = ChangePasswordSerializer
    permission_classes = [IsAuthenticated]

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        try:
            change_user_password(
                user=request.user,
                current_password=data["current_password"],
                new_password=data["new_password"],
            )
        except InvalidCurrentPassword as exc:
            raise serializers.ValidationError({
                "current_password": "Current password is incorrect.",
            }) from exc
        except SamePasswordError as exc:
            raise serializers.ValidationError({
                "new_password": "New password must differ from current password.",
            }) from exc
        except DjangoValidationError as exp:
            raise serializers.ValidationError({
                "new_password": exp.messages,
            }) from exp

        return Response(
            {"detail": "Password changed successfully."},
            status=status.HTTP_200_OK,
        )


class ForgotPasswordView(generics.GenericAPIView):
    serializer_class = ForgotPasswordSerializer
    permission_classes = [AllowAny]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "password_forgot"

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        request_password_reset(
            email=serializer.validated_data["email"],
        )

        return Response(
            {
                "detail": (
                    "If an account with this email exists, "
                    "password reset instructions have been sent."
                ),
            },
            status=status.HTTP_200_OK,
        )


class ResetPasswordView(generics.GenericAPIView):
    serializer_class = ResetPasswordSerializer
    permission_classes = [AllowAny]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "password_reset"

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        try:
            reset_user_password(
                uidb64=data["uid"],
                token=data["token"],
                new_password=data["new_password"],
            )
        except InvalidPasswordResetToken as exp:
            raise serializers.ValidationError({
                "detail": "Password reset link is invalid or expired.",
            }) from exp
        except SamePasswordError as exp:
            raise serializers.ValidationError({
                "new_password": "New password must differ from current password.",
            }) from exp
        except DjangoValidationError as exp:
            raise serializers.ValidationError({
                "new_password": exp.messages,
            }) from exp

        return Response(
            {"detail": "Password has been reset successfully."},
            status=status.HTTP_200_OK,
        )


class LogoutView(generics.GenericAPIView):
    serializer_class = LogoutSerializer
    permission_classes = [AllowAny]

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            logout_user(
                refresh_token=serializer.validated_data["refresh"],
            )
        except InvalidRefreshToken as exc:
            raise serializers.ValidationError({
                "refresh": "Refresh token is invalid, expired, or already revoked.",
            }) from exc

        return Response(
            {"detail": "Logged out successfully."},
            status=status.HTTP_200_OK,
        )
