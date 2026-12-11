from rest_framework import generics
from rest_framework.permissions import AllowAny

from apps.users.api.serializers import RegistrationSerializer


class RegistrationView(generics.CreateAPIView):
    """
    API endpoint for user registration.
    """

    serializer_class = RegistrationSerializer
    permission_classes = [AllowAny]