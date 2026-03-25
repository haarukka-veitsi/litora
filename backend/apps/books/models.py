import uuid
from django.db import models
from django.conf import settings
from django.core.validators import MinValueValidator, MaxValueValidator
from django.db.models import Avg


class Book(models.Model):
    STATUS_SUGGESTED = 'suggested'
    STATUS_VOTING = 'voting'
    STATUS_CURRENT = 'current'
    STATUS_FINISHED = 'finished'
    STATUS_ARCHIVED = 'archived'
    STATUS_CHOICES = [
        (STATUS_SUGGESTED, 'Suggested'),
        (STATUS_VOTING, 'Voting'),
        (STATUS_CURRENT, 'Currently Reading'),
        (STATUS_FINISHED, 'Finished'),
        (STATUS_ARCHIVED, 'Archived'),
    ]

    SOURCE_MANUAL = 'manual'
    SOURCE_OPEN_LIBRARY = 'open_library'
    SOURCE_CHOICES = [
        (SOURCE_MANUAL, 'Manual'),
        (SOURCE_OPEN_LIBRARY, 'Open Library'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    club = models.ForeignKey(
        'clubs.Club', on_delete=models.CASCADE, related_name='books'
    )
    title = models.CharField(max_length=255)
    author = models.CharField(max_length=255)
    description = models.TextField(blank=True, default='')
    cover_url = models.URLField(blank=True, default='')
    cover_image = models.ImageField(upload_to='books/covers/', blank=True, null=True)
    isbn = models.CharField(max_length=20, blank=True, default='')
    pages = models.PositiveIntegerField(null=True, blank=True)
    published_date = models.CharField(max_length=20, blank=True, default='')
    open_library_id = models.CharField(max_length=50, blank=True, default='')
    source = models.CharField(max_length=20, choices=SOURCE_CHOICES, default=SOURCE_MANUAL)
    read_url = models.URLField(blank=True, default='', verbose_name='Where to read')
    buy_url = models.URLField(blank=True, default='', verbose_name='Where to buy')
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default=STATUS_SUGGESTED)
    suggested_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name='suggested_books'
    )
    suggested_at = models.DateTimeField(auto_now_add=True)
    started_at = models.DateTimeField(null=True, blank=True)
    finished_at = models.DateTimeField(null=True, blank=True)
    avg_rating = models.FloatField(null=True, blank=True)

    class Meta:
        db_table = 'books_book'
        ordering = ['-suggested_at']

    def __str__(self):
        return f'{self.title} by {self.author} [{self.club.name}]'

    @property
    def cover(self):
        """Returns cover_image URL if available, falls back to cover_url."""
        if self.cover_image:
            return self.cover_image.url
        return self.cover_url or None

    def update_avg_rating(self):
        result = self.ratings.aggregate(avg=Avg('score'))
        self.avg_rating = result['avg']
        self.save(update_fields=['avg_rating'])


class VotingSession(models.Model):
    STATUS_OPEN = 'open'
    STATUS_CLOSED = 'closed'
    STATUS_CHOICES = [
        (STATUS_OPEN, 'Open'),
        (STATUS_CLOSED, 'Closed'),
    ]

    club = models.ForeignKey(
        'clubs.Club', on_delete=models.CASCADE, related_name='voting_sessions'
    )
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default=STATUS_OPEN)
    opened_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name='opened_sessions'
    )
    opened_at = models.DateTimeField(auto_now_add=True)
    closed_at = models.DateTimeField(null=True, blank=True)
    winner = models.ForeignKey(
        Book, on_delete=models.SET_NULL, null=True, blank=True, related_name='won_sessions'
    )

    class Meta:
        db_table = 'books_votingsession'
        ordering = ['-opened_at']
        # Enforce only one open session per club at DB level
        constraints = [
            models.UniqueConstraint(
                fields=['club'],
                condition=models.Q(status='open'),
                name='unique_open_session_per_club'
            )
        ]

    def __str__(self):
        return f'VotingSession for {self.club.name} [{self.status}]'

    def close(self):
        from django.db.models import Avg
        from django.utils import timezone

        # Find winner — highest average vote score
        winner = (
            Book.objects.filter(club=self.club, status=Book.STATUS_VOTING)
            .annotate(avg_score=Avg('votes__score'))
            .order_by('-avg_score')
            .first()
        )

        if winner:
            # Winner becomes current
            winner.status = Book.STATUS_CURRENT
            winner.save(update_fields=['status'])
            self.winner = winner

        # All other voting books → archived
        Book.objects.filter(
            club=self.club, status=Book.STATUS_VOTING
        ).exclude(id=winner.id if winner else None).update(status=Book.STATUS_ARCHIVED)

        self.status = self.STATUS_CLOSED
        self.closed_at = timezone.now()
        self.save()


class Vote(models.Model):
    book = models.ForeignKey(Book, on_delete=models.CASCADE, related_name='votes')
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='votes'
    )
    score = models.PositiveIntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(100)]
    )
    voted_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'books_vote'
        unique_together = [('book', 'user')]

    def __str__(self):
        return f'{self.user.username} → {self.book.title}: {self.score}'


class Rating(models.Model):
    book = models.ForeignKey(Book, on_delete=models.CASCADE, related_name='ratings')
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='ratings'
    )
    score = models.PositiveIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)]
    )
    review = models.TextField(blank=True, default='')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'books_rating'
        unique_together = [('book', 'user')]
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.user.username} rated {self.book.title}: {self.score}/5'
