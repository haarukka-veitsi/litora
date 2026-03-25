from rest_framework import generics, permissions
from .models import User
from .serializers import UserSerializer, UserPublicSerializer


class MeView(generics.RetrieveUpdateAPIView):
    serializer_class = UserSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        return self.request.user


class UserPublicView(generics.RetrieveAPIView):
    serializer_class = UserPublicSerializer
    queryset = User.objects.all()
    lookup_field = 'id'
