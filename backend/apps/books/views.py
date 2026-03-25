import requests
from rest_framework import generics, status, permissions
from rest_framework.response import Response
from rest_framework.views import APIView
from django.shortcuts import get_object_or_404
from django.utils import timezone

from .models import Book, VotingSession, Vote, Rating
from .serializers import (
    BookSerializer, BookCreateSerializer, BookUpdateSerializer,
    VotingSessionSerializer, VoteSerializer, RatingSerializer
)
from apps.clubs.models import Club, Membership
from apps.clubs.permissions import IsClubAdmin, IsClubMember


def get_club_or_404(club_id, user):
    club = get_object_or_404(Club, id=club_id, is_active=True)
    if not club.memberships.filter(user=user, is_active=True).exists():
        from rest_framework.exceptions import PermissionDenied
        raise PermissionDenied('You are not a member of this club.')
    return club


def is_club_admin(club, user):
    return club.memberships.filter(user=user, role=Membership.ROLE_ADMIN, is_active=True).exists()


class BookListCreateView(generics.ListCreateAPIView):
    permission_classes = [permissions.IsAuthenticated]

    def get_serializer_class(self):
        return BookCreateSerializer if self.request.method == 'POST' else BookSerializer

    def get_queryset(self):
        club = get_club_or_404(self.kwargs['club_id'], self.request.user)
        status_filter = self.request.query_params.get('status')
        qs = club.books.select_related('suggested_by').prefetch_related('votes', 'ratings')
        if status_filter:
            qs = qs.filter(status=status_filter)
        return qs

    def get_serializer_context(self):
        ctx = super().get_serializer_context()
        ctx['club'] = get_club_or_404(self.kwargs['club_id'], self.request.user)
        return ctx

    def perform_create(self, serializer):
        serializer.save()


class BookDetailView(generics.RetrieveUpdateDestroyAPIView):
    permission_classes = [permissions.IsAuthenticated]

    def get_serializer_class(self):
        if self.request.method in ['PUT', 'PATCH']:
            return BookUpdateSerializer
        return BookSerializer

    def get_object(self):
        club = get_club_or_404(self.kwargs['club_id'], self.request.user)
        return get_object_or_404(Book, id=self.kwargs['book_id'], club=club)

    def destroy(self, request, *args, **kwargs):
        book = self.get_object()
        club = get_club_or_404(self.kwargs['club_id'], request.user)
        if not is_club_admin(club, request.user) and book.suggested_by != request.user:
            return Response(status=status.HTTP_403_FORBIDDEN)
        if book.status == Book.STATUS_CURRENT:
            return Response(
                {'detail': 'Cannot delete the currently reading book.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        book.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class BookStatusView(APIView):
    """Admin-only: mark a book as finished."""
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, club_id, book_id):
        club = get_club_or_404(club_id, request.user)
        if not is_club_admin(club, request.user):
            return Response(status=status.HTTP_403_FORBIDDEN)

        book = get_object_or_404(Book, id=book_id, club=club, status=Book.STATUS_CURRENT)
        book.status = Book.STATUS_FINISHED
        book.finished_at = timezone.now()
        book.save(update_fields=['status', 'finished_at'])
        return Response(BookSerializer(book, context={'request': request}).data)


class VotingSessionView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, club_id):
        """Get active voting session for club."""
        club = get_club_or_404(club_id, request.user)
        session = VotingSession.objects.filter(club=club, status=VotingSession.STATUS_OPEN).first()
        if not session:
            return Response({'detail': 'No active voting session.'}, status=status.HTTP_404_NOT_FOUND)
        return Response(VotingSessionSerializer(session, context={'request': request}).data)

    def post(self, request, club_id):
        """Admin opens a voting session."""
        club = get_club_or_404(club_id, request.user)
        if not is_club_admin(club, request.user):
            return Response(status=status.HTTP_403_FORBIDDEN)

        if VotingSession.objects.filter(club=club, status=VotingSession.STATUS_OPEN).exists():
            return Response(
                {'detail': 'A voting session is already open.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        suggested_books = Book.objects.filter(club=club, status=Book.STATUS_SUGGESTED)
        if not suggested_books.exists():
            return Response(
                {'detail': 'No suggested books to vote on.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Move suggested books to voting status
        suggested_books.update(status=Book.STATUS_VOTING)

        session = VotingSession.objects.create(club=club, opened_by=request.user)
        return Response(
            VotingSessionSerializer(session, context={'request': request}).data,
            status=status.HTTP_201_CREATED
        )

    def delete(self, request, club_id):
        """Admin closes voting session."""
        club = get_club_or_404(club_id, request.user)
        if not is_club_admin(club, request.user):
            return Response(status=status.HTTP_403_FORBIDDEN)

        session = get_object_or_404(VotingSession, club=club, status=VotingSession.STATUS_OPEN)
        session.close()
        return Response(VotingSessionSerializer(session, context={'request': request}).data)


class VoteView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, club_id, book_id):
        club = get_club_or_404(club_id, request.user)
        book = get_object_or_404(Book, id=book_id, club=club, status=Book.STATUS_VOTING)

        if not VotingSession.objects.filter(club=club, status=VotingSession.STATUS_OPEN).exists():
            return Response(
                {'detail': 'No active voting session.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        serializer = VoteSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        vote, created = Vote.objects.update_or_create(
            book=book,
            user=request.user,
            defaults={'score': serializer.validated_data['score']}
        )
        return Response(VoteSerializer(vote).data, status=status.HTTP_201_CREATED if created else status.HTTP_200_OK)


class RatingListCreateView(generics.ListCreateAPIView):
    serializer_class = RatingSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        club = get_club_or_404(self.kwargs['club_id'], self.request.user)
        book = get_object_or_404(Book, id=self.kwargs['book_id'], club=club, status=Book.STATUS_FINISHED)
        return book.ratings.select_related('user')

    def perform_create(self, serializer):
        club = get_club_or_404(self.kwargs['club_id'], self.request.user)
        book = get_object_or_404(Book, id=self.kwargs['book_id'], club=club, status=Book.STATUS_FINISHED)
        if book.ratings.filter(user=self.request.user).exists():
            from rest_framework.exceptions import ValidationError
            raise ValidationError('You have already rated this book.')
        serializer.save(book=book, user=self.request.user)


class RatingDetailView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = RatingSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        club = get_club_or_404(self.kwargs['club_id'], self.request.user)
        book = get_object_or_404(Book, id=self.kwargs['book_id'], club=club)
        return get_object_or_404(Rating, id=self.kwargs['rating_id'], book=book, user=self.request.user)


class OpenLibrarySearchView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        query = request.query_params.get('q', '').strip()
        if not query:
            return Response({'detail': 'Query parameter "q" is required.'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            resp = requests.get(
                'https://openlibrary.org/search.json',
                params={'q': query, 'limit': 10, 'fields': 'key,title,author_name,isbn,cover_i,number_of_pages_median,first_publish_year'},
                timeout=5
            )
            resp.raise_for_status()
            data = resp.json()

            results = []
            for doc in data.get('docs', []):
                cover_id = doc.get('cover_i')
                results.append({
                    'open_library_id': doc.get('key', '').replace('/works/', ''),
                    'title': doc.get('title', ''),
                    'author': ', '.join(doc.get('author_name', [])),
                    'isbn': (doc.get('isbn') or [''])[0],
                    'pages': doc.get('number_of_pages_median'),
                    'published_date': str(doc.get('first_publish_year', '')),
                    'cover_url': f'https://covers.openlibrary.org/b/id/{cover_id}-L.jpg' if cover_id else '',
                    'source': 'open_library',
                })
            return Response({'results': results})

        except requests.RequestException:
            return Response(
                {'detail': 'Failed to reach Open Library. Please try again.'},
                status=status.HTTP_503_SERVICE_UNAVAILABLE
            )
