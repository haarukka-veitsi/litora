from rest_framework import generics, status, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.viewsets import ModelViewSet
from django.shortcuts import get_object_or_404
from django.utils import timezone

from .models import Club, Membership, Invitation
from .serializers import (
    ClubSerializer, ClubCreateSerializer,
    MembershipSerializer, InvitationSerializer, InviteCreateSerializer
)
from .permissions import IsClubMember, IsClubAdmin
from .tasks import send_invitation_email


class ClubViewSet(ModelViewSet):
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Club.objects.filter(
            memberships__user=self.request.user,
            memberships__is_active=True,
            is_active=True
        ).distinct().prefetch_related('memberships__user')

    def get_serializer_class(self):
        if self.action == 'create':
            return ClubCreateSerializer
        return ClubSerializer

    def get_permissions(self):
        if self.action in ['update', 'partial_update', 'destroy']:
            return [permissions.IsAuthenticated(), IsClubAdmin()]
        return [permissions.IsAuthenticated()]

    def destroy(self, request, *args, **kwargs):
        club = self.get_object()
        club.is_active = False
        club.save()
        return Response(status=status.HTTP_204_NO_CONTENT)


class ClubMembersView(generics.ListAPIView):
    serializer_class = MembershipSerializer
    permission_classes = [permissions.IsAuthenticated, IsClubMember]

    def get_queryset(self):
        club = get_object_or_404(Club, id=self.kwargs['club_id'], is_active=True)
        self.check_object_permissions(self.request, club)
        return club.memberships.filter(is_active=True).select_related('user')


class InviteMemberView(APIView):
    permission_classes = [permissions.IsAuthenticated, IsClubAdmin]

    def post(self, request, club_id):
        club = get_object_or_404(Club, id=club_id, is_active=True)
        self.check_object_permissions(request, club)

        serializer = InviteCreateSerializer(data=request.data, context={'club': club})
        serializer.is_valid(raise_exception=True)

        invitation = Invitation.objects.create(
            club=club,
            invited_by=request.user,
            email=serializer.validated_data['email']
        )
        send_invitation_email.delay(str(invitation.id))
        return Response(InvitationSerializer(invitation).data, status=status.HTTP_201_CREATED)


class AcceptInvitationView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, token):
        invitation = get_object_or_404(Invitation, id=token, status=Invitation.STATUS_PENDING)

        if invitation.is_expired:
            invitation.status = Invitation.STATUS_EXPIRED
            invitation.save()
            return Response({'detail': 'Invitation has expired.'}, status=status.HTTP_400_BAD_REQUEST)

        if invitation.email != request.user.email:
            return Response(
                {'detail': 'This invitation was sent to a different email address.'},
                status=status.HTTP_403_FORBIDDEN
            )

        # Check club membership cap
        from django.conf import settings
        active_clubs = request.user.memberships.filter(is_active=True).count()
        if active_clubs >= settings.LITORA_MAX_CLUBS_PER_USER:
            return Response(
                {'detail': f'You can be a member of at most {settings.LITORA_MAX_CLUBS_PER_USER} clubs.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        Membership.objects.get_or_create(
            club=invitation.club,
            user=request.user,
            defaults={'role': Membership.ROLE_MEMBER}
        )
        invitation.status = Invitation.STATUS_ACCEPTED
        invitation.save()

        return Response(ClubSerializer(invitation.club, context={'request': request}).data)


class DeclineInvitationView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, token):
        invitation = get_object_or_404(Invitation, id=token, status=Invitation.STATUS_PENDING)
        if invitation.email != request.user.email:
            return Response(status=status.HTTP_403_FORBIDDEN)
        invitation.status = Invitation.STATUS_DECLINED
        invitation.save()
        return Response({'detail': 'Invitation declined.'})


class MyInvitationsView(generics.ListAPIView):
    serializer_class = InvitationSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Invitation.objects.filter(
            email=self.request.user.email,
            status=Invitation.STATUS_PENDING
        ).select_related('club', 'invited_by')


class LeaveClubView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, club_id):
        membership = get_object_or_404(
            Membership, club_id=club_id, user=request.user, is_active=True
        )
        if membership.role == Membership.ROLE_ADMIN:
            admins_count = Membership.objects.filter(
                club_id=club_id, role=Membership.ROLE_ADMIN, is_active=True
            ).count()
            if admins_count <= 1:
                return Response(
                    {'detail': 'Transfer admin role before leaving.'},
                    status=status.HTTP_400_BAD_REQUEST
                )
        membership.is_active = False
        membership.save()
        return Response({'detail': 'Left club successfully.'})
