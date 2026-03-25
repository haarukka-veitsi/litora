from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    ClubViewSet, ClubMembersView, InviteMemberView,
    AcceptInvitationView, DeclineInvitationView,
    MyInvitationsView, LeaveClubView
)

router = DefaultRouter()
router.register('', ClubViewSet, basename='club')

urlpatterns = [
    path('invitations/mine/', MyInvitationsView.as_view(), name='my-invitations'),
    path('invitations/<uuid:token>/accept/', AcceptInvitationView.as_view(), name='accept-invitation'),
    path('invitations/<uuid:token>/decline/', DeclineInvitationView.as_view(), name='decline-invitation'),
    path('<uuid:club_id>/members/', ClubMembersView.as_view(), name='club-members'),
    path('<uuid:club_id>/invite/', InviteMemberView.as_view(), name='club-invite'),
    path('<uuid:club_id>/leave/', LeaveClubView.as_view(), name='club-leave'),
    path('', include(router.urls)),
]
