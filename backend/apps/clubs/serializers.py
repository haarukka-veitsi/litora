from rest_framework import serializers
from django.conf import settings
from .models import Club, Membership, Invitation
from apps.users.serializers import UserPublicSerializer


class MembershipSerializer(serializers.ModelSerializer):
    user = UserPublicSerializer(read_only=True)

    class Meta:
        model = Membership
        fields = ['id', 'user', 'role', 'joined_at']
        read_only_fields = fields


class ClubSerializer(serializers.ModelSerializer):
    member_count = serializers.IntegerField(read_only=True)
    my_role = serializers.SerializerMethodField()
    created_by = UserPublicSerializer(read_only=True)

    class Meta:
        model = Club
        fields = ['id', 'name', 'description', 'created_by', 'created_at', 'member_count', 'my_role']
        read_only_fields = ['id', 'created_by', 'created_at', 'member_count', 'my_role']

    def get_my_role(self, obj):
        request = self.context.get('request')
        if not request or not request.user.is_authenticated:
            return None
        membership = obj.memberships.filter(user=request.user, is_active=True).first()
        return membership.role if membership else None


class ClubCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Club
        fields = ['name', 'description']

    def validate(self, attrs):
        user = self.context['request'].user
        active_clubs = user.memberships.filter(is_active=True).count()
        if active_clubs >= settings.LITORA_MAX_CLUBS_PER_USER:
            raise serializers.ValidationError(
                f'You can be a member of at most {settings.LITORA_MAX_CLUBS_PER_USER} clubs.'
            )
        return attrs

    def create(self, validated_data):
        user = self.context['request'].user
        club = Club.objects.create(created_by=user, **validated_data)
        Membership.objects.create(club=club, user=user, role=Membership.ROLE_ADMIN)
        return club


class InvitationSerializer(serializers.ModelSerializer):
    invited_by = UserPublicSerializer(read_only=True)
    club = ClubSerializer(read_only=True)

    class Meta:
        model = Invitation
        fields = ['id', 'club', 'invited_by', 'email', 'status', 'created_at', 'expires_at']
        read_only_fields = fields


class InviteCreateSerializer(serializers.Serializer):
    email = serializers.EmailField()

    def validate_email(self, value):
        club = self.context['club']
        from apps.users.models import User
        try:
            user = User.objects.get(email=value)
            if club.memberships.filter(user=user, is_active=True).exists():
                raise serializers.ValidationError('This user is already a member of this club.')
        except User.DoesNotExist:
            pass
        if club.invitations.filter(email=value, status=Invitation.STATUS_PENDING).exists():
            raise serializers.ValidationError('An invitation is already pending for this email.')
        return value
