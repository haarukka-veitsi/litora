from rest_framework.permissions import BasePermission
from .models import Membership


class IsClubMember(BasePermission):
    def has_object_permission(self, request, view, obj):
        club = obj if hasattr(obj, 'memberships') else getattr(obj, 'club', None)
        if not club:
            return False
        return club.memberships.filter(user=request.user, is_active=True).exists()


class IsClubAdmin(BasePermission):
    def has_object_permission(self, request, view, obj):
        club = obj if hasattr(obj, 'memberships') else getattr(obj, 'club', None)
        if not club:
            return False
        return club.memberships.filter(
            user=request.user, role=Membership.ROLE_ADMIN, is_active=True
        ).exists()
