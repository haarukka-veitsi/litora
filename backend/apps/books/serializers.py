from rest_framework import serializers
from django.db.models import Avg
from .models import Book, VotingSession, Vote, Rating
from apps.users.serializers import UserPublicSerializer


class BookSerializer(serializers.ModelSerializer):
    suggested_by = UserPublicSerializer(read_only=True)
    cover = serializers.SerializerMethodField()
    my_vote = serializers.SerializerMethodField()
    avg_vote_score = serializers.SerializerMethodField()
    vote_count = serializers.SerializerMethodField()

    class Meta:
        model = Book
        fields = [
            'id', 'club', 'title', 'author', 'description',
            'cover_url', 'cover_image', 'cover',
            'isbn', 'pages', 'published_date',
            'open_library_id', 'source',
            'read_url', 'buy_url',
            'status', 'suggested_by', 'suggested_at',
            'started_at', 'finished_at',
            'avg_rating', 'my_vote', 'avg_vote_score', 'vote_count',
        ]
        read_only_fields = [
            'id', 'club', 'suggested_by', 'suggested_at',
            'avg_rating', 'my_vote', 'avg_vote_score', 'vote_count', 'cover'
        ]

    def get_cover(self, obj):
        request = self.context.get('request')
        if obj.cover_image:
            url = obj.cover_image.url
            if request:
                return request.build_absolute_uri(url)
            return url
        return obj.cover_url or None

    def get_my_vote(self, obj):
        request = self.context.get('request')
        if not request or not request.user.is_authenticated:
            return None
        vote = obj.votes.filter(user=request.user).first()
        return vote.score if vote else None

    def get_avg_vote_score(self, obj):
        result = obj.votes.aggregate(avg=Avg('score'))
        avg = result['avg']
        return round(avg, 1) if avg is not None else None

    def get_vote_count(self, obj):
        return obj.votes.count()


class BookCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Book
        fields = [
            'title', 'author', 'description',
            'cover_url', 'cover_image',
            'isbn', 'pages', 'published_date',
            'open_library_id', 'source',
            'read_url', 'buy_url',
        ]

    def create(self, validated_data):
        validated_data['club'] = self.context['club']
        validated_data['suggested_by'] = self.context['request'].user
        return super().create(validated_data)


class BookUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Book
        fields = [
            'title', 'author', 'description',
            'cover_url', 'cover_image',
            'isbn', 'pages', 'published_date',
            'read_url', 'buy_url',
        ]


class VotingSessionSerializer(serializers.ModelSerializer):
    opened_by = UserPublicSerializer(read_only=True)
    winner = BookSerializer(read_only=True)
    books = serializers.SerializerMethodField()

    class Meta:
        model = VotingSession
        fields = ['id', 'club', 'status', 'opened_by', 'opened_at', 'closed_at', 'winner', 'books']
        read_only_fields = fields

    def get_books(self, obj):
        books = Book.objects.filter(club=obj.club, status=Book.STATUS_VOTING)
        return BookSerializer(books, many=True, context=self.context).data


class VoteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Vote
        fields = ['id', 'book', 'score', 'voted_at']
        read_only_fields = ['id', 'voted_at']

    def validate_score(self, value):
        if not 0 <= value <= 100:
            raise serializers.ValidationError('Score must be between 0 and 100.')
        return value


class RatingSerializer(serializers.ModelSerializer):
    user = UserPublicSerializer(read_only=True)

    class Meta:
        model = Rating
        fields = ['id', 'book', 'user', 'score', 'review', 'created_at', 'updated_at']
        read_only_fields = ['id', 'user', 'created_at', 'updated_at']

    def validate_score(self, value):
        if not 1 <= value <= 5:
            raise serializers.ValidationError('Score must be between 1 and 5.')
        return value
