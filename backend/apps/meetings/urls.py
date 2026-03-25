from django.urls import path
from .views import MeetingListCreateView, MeetingDetailView, RSVPView

urlpatterns = [
    path('<uuid:club_id>/meetings/', MeetingListCreateView.as_view(), name='club-meetings'),
    path('<uuid:club_id>/meetings/<uuid:meeting_id>/', MeetingDetailView.as_view(), name='meeting-detail'),
    path('<uuid:club_id>/meetings/<uuid:meeting_id>/rsvp/', RSVPView.as_view(), name='meeting-rsvp'),
]
