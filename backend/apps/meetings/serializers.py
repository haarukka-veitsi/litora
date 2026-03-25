from rest_framework import serializers
from .models import Meeting, RSVP
from apps.users.serializers import UserPublicSerializer
from apps.books.serializers import BookSerializer


class RSVPSerializer(serializers.ModelSerializer):
    user = UserPublicSerializer(read_only=True)

    class Meta:
        model = RSVP
        fields = ['id', 'user', 'status', 'updated_at']
        read_only_fields = ['id', 'user', 'updated_at']


class MeetingSerializer(serializers.ModelSerializer):
    created_by = UserPublicSerializer(read_only=True)
    book = BookSerializer(read_only=True)
    book_id = serializers.UUIDField(write_only=True, required=False, allow_null=True)
    rsvps = RSVPSerializer(many=True, read_only=True)
    my_rsvp = serializers.SerializerMethodField()
    attending_count = serializers.SerializerMethodField()

    class Meta:
        model = Meeting
        fields = [
            'id', 'club', 'book', 'book_id', 'title', 'description',
            'type', 'location', 'scheduled_at',
            'created_by', 'created_at',
            'rsvps', 'my_rsvp', 'attending_count',
        ]
        read_only_fields = ['id', 'club', 'created_by', 'created_at']

    def get_my_rsvp(self, obj):
        request = self.context.get('request')
        if not request or not request.user.is_authenticated:
            return None
        rsvp = obj.rsvps.filter(user=request.user).first()
        return rsvp.status if rsvp else None

    def get_attending_count(self, obj):
        return obj.rsvps.filter(status=RSVP.STATUS_ATTENDING).count()


class MeetingCreateSerializer(serializers.ModelSerializer):
    book_id = serializers.UUIDField(required=False, allow_null=True)

    class Meta:
        model = Meeting
        fields = ['title', 'description', 'type', 'location', 'scheduled_at', 'book_id']

    def validate_book_id(self, value):
        if value is None:
            return value
        from apps.books.models import Book
        club = self.context['club']
        try:
            book = Book.objects.get(id=value, club=club)
            if book.status not in [Book.STATUS_CURRENT, Book.STATUS_FINISHED]:
                raise serializers.ValidationError(
                    'You can only link current or recently finished books.'
                )
        except Book.DoesNotExist:
            raise serializers.ValidationError('Book not found in this club.')
        return value

    def create(self, validated_data):
        book_id = validated_data.pop('book_id', None)
        meeting = Meeting.objects.create(
            club=self.context['club'],
            created_by=self.context['request'].user,
            book_id=book_id,
            **validated_data
        )
        return meeting
