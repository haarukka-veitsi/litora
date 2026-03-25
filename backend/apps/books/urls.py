from django.urls import path
from .views import (
    BookListCreateView, BookDetailView, BookStatusView,
    VotingSessionView, VoteView,
    RatingListCreateView, RatingDetailView,
    OpenLibrarySearchView,
)

urlpatterns = [
    path('search/open-library/', OpenLibrarySearchView.as_view(), name='open-library-search'),
    path('<uuid:club_id>/books/', BookListCreateView.as_view(), name='club-books'),
    path('<uuid:club_id>/books/<uuid:book_id>/', BookDetailView.as_view(), name='club-book-detail'),
    path('<uuid:club_id>/books/<uuid:book_id>/finish/', BookStatusView.as_view(), name='club-book-finish'),
    path('<uuid:club_id>/books/<uuid:book_id>/vote/', VoteView.as_view(), name='book-vote'),
    path('<uuid:club_id>/books/<uuid:book_id>/ratings/', RatingListCreateView.as_view(), name='book-ratings'),
    path('<uuid:club_id>/books/<uuid:book_id>/ratings/<int:rating_id>/', RatingDetailView.as_view(), name='book-rating-detail'),
    path('<uuid:club_id>/voting-session/', VotingSessionView.as_view(), name='voting-session'),
]
