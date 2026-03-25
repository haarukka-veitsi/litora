from rest_framework import generics, status, permissions
from rest_framework.response import Response
from rest_framework.views import APIView
from django.shortcuts import get_object_or_404

from .models import Meeting, RSVP
from .serializers import MeetingSerializer, MeetingCreateSerializer, RSVPSerializer
from apps.clubs.models import Club, Membership


def get_club_or_404(club_id, user):
    club = get_object_or_404(Club, id=club_id, is_active=True)
    if not club.memberships.filter(user=user, is_active=True).exists():
        from rest_framework.exceptions import PermissionDenied
        raise PermissionDenied('You are not a member of this club.')
    return club


def is_club_admin(club, user):
    return club.memberships.filter(user=user, role=Membership.ROLE_ADMIN, is_active=True).exists()


class MeetingListCreateView(generics.ListCreateAPIView):
    permission_classes = [permissions.IsAuthenticated]

    def get_serializer_class(self):
        return MeetingCreateSerializer if self.request.method == 'POST' else MeetingSerializer

    def get_queryset(self):
        club = get_club_or_404(self.kwargs['club_id'], self.request.user)
        return club.meetings.select_related('created_by', 'book').prefetch_related('rsvps__user')

    def get_serializer_context(self):
        ctx = super().get_serializer_context()
        ctx['club'] = get_club_or_404(self.kwargs['club_id'], self.request.user)
        return ctx

    def create(self, request, *args, **kwargs):
        club = get_club_or_404(self.kwargs['club_id'], request.user)
        if not is_club_admin(club, request.user):
            return Response(status=status.HTTP_403_FORBIDDEN)
        return super().create(request, *args, **kwargs)


class MeetingDetailView(generics.RetrieveUpdateDestroyAPIView):
    permission_classes = [permissions.IsAuthenticated]

    def get_serializer_class(self):
        if self.request.method in ['PUT', 'PATCH']:
            return MeetingCreateSerializer
        return MeetingSerializer

    def get_object(self):
        club = get_club_or_404(self.kwargs['club_id'], self.request.user)
        return get_object_or_404(Meeting, id=self.kwargs['meeting_id'], club=club)

    def update(self, request, *args, **kwargs):
        club = get_club_or_404(self.kwargs['club_id'], request.user)
        if not is_club_admin(club, request.user):
            return Response(status=status.HTTP_403_FORBIDDEN)
        return super().update(request, *args, **kwargs)

    def destroy(self, request, *args, **kwargs):
        club = get_club_or_404(self.kwargs['club_id'], request.user)
        if not is_club_admin(club, request.user):
            return Response(status=status.HTTP_403_FORBIDDEN)
        return super().destroy(request, *args, **kwargs)


class RSVPView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, club_id, meeting_id):
        club = get_club_or_404(club_id, request.user)
        meeting = get_object_or_404(Meeting, id=meeting_id, club=club)

        rsvp_status = request.data.get('status')
        valid = [RSVP.STATUS_ATTENDING, RSVP.STATUS_MAYBE, RSVP.STATUS_NOT_ATTENDING]
        if rsvp_status not in valid:
            return Response(
                {'detail': f'Status must be one of: {", ".join(valid)}'},
                status=status.HTTP_400_BAD_REQUEST
            )

        rsvp, _ = RSVP.objects.update_or_create(
            meeting=meeting,
            user=request.user,
            defaults={'status': rsvp_status}
        )
        return Response(RSVPSerializer(rsvp).data)
