import uuid
from django.db import models
from django.conf import settings


class Meeting(models.Model):
    TYPE_ONLINE = 'online'
    TYPE_OFFLINE = 'offline'
    TYPE_CHOICES = [
        (TYPE_ONLINE, 'Online'),
        (TYPE_OFFLINE, 'Offline'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    club = models.ForeignKey(
        'clubs.Club', on_delete=models.CASCADE, related_name='meetings'
    )
    book = models.ForeignKey(
        'books.Book',
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='meetings'
    )
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True, default='')
    type = models.CharField(max_length=10, choices=TYPE_CHOICES, default=TYPE_ONLINE)
    location = models.CharField(max_length=500, blank=True, default='', help_text='URL for online, address for offline')
    scheduled_at = models.DateTimeField()
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name='created_meetings'
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'meetings_meeting'
        ordering = ['scheduled_at']

    def __str__(self):
        return f'{self.title} — {self.club.name}'


class RSVP(models.Model):
    STATUS_ATTENDING = 'attending'
    STATUS_MAYBE = 'maybe'
    STATUS_NOT_ATTENDING = 'not_attending'
    STATUS_CHOICES = [
        (STATUS_ATTENDING, 'Attending'),
        (STATUS_MAYBE, 'Maybe'),
        (STATUS_NOT_ATTENDING, 'Not Attending'),
    ]

    meeting = models.ForeignKey(Meeting, on_delete=models.CASCADE, related_name='rsvps')
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='rsvps'
    )
    status = models.CharField(max_length=20, choices=STATUS_CHOICES)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'meetings_rsvp'
        unique_together = [('meeting', 'user')]
        ordering = ['updated_at']

    def __str__(self):
        return f'{self.user.username} → {self.meeting.title}: {self.status}'
