from rest_framework import generics
from rest_framework.permissions import AllowAny, IsAuthenticated

from apps.users.api.serializers import (
    CurrentUserSerializer,
    RegistrationSerializer,
)


class RegistrationView(generics.CreateAPIView):
    """
    API endpoint for user registration.
    """

    serializer_class = RegistrationSerializer
    permission_classes = [AllowAny]


class CurrentUserView(generics.RetrieveAPIView):
    """
    API endpoint for retrieving the currently authenticated user.
    """

    serializer_class = CurrentUserSerializer
    permission_classes = [IsAuthenticated]

    def get_object(self):
        return self.request.user
