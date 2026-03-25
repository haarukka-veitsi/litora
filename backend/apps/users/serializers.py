from rest_framework import serializers
from dj_rest_auth.registration.serializers import RegisterSerializer as BaseRegisterSerializer
from .models import User


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'email', 'username', 'bio', 'date_joined']
        read_only_fields = ['id', 'email', 'date_joined']


class UserDetailSerializer(UserSerializer):
    """Used by dj-rest-auth for /auth/user/ endpoint."""
    pass


class UserPublicSerializer(serializers.ModelSerializer):
    """Minimal user info shown to other club members."""
    class Meta:
        model = User
        fields = ['id', 'username', 'bio']
        read_only_fields = fields


class RegisterSerializer(BaseRegisterSerializer):
    username = serializers.CharField(max_length=50)

    def get_cleaned_data(self):
        data = super().get_cleaned_data()
        data['username'] = self.validated_data.get('username', '')
        return data

    def save(self, request):
        user = super().save(request)
        user.username = self.cleaned_data.get('username', '')
        user.save()
        return user
