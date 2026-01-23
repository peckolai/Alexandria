from rest_framework import serializers
from django.contrib.auth.models import User
from .models import Book, Lease, Reservation


class UserSerializer(serializers.ModelSerializer):
    """
    Serializer for User model.
    """
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'first_name', 'last_name']
        read_only_fields = ['id']


class BookSerializer(serializers.ModelSerializer):
    """
    Serializer for Book model.
    Includes the current_status method from the model.
    """
    current_status = serializers.SerializerMethodField()
    available_copies = serializers.ReadOnlyField()
    cover = serializers.ImageField(required=False, allow_null=True)
    
    class Meta:
        model = Book
        fields = [
            'id', 'title', 'author', 'isbn', 'summary', 'cover',
            'total_copies', 'available_copies', 'current_status',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']
    
    def get_current_status(self, obj):
        """Get the current status from the model method."""
        return obj.current_status()


class LeaseSerializer(serializers.ModelSerializer):
    """
    Serializer for Lease model.
    """
    user = UserSerializer(read_only=True)
    book = BookSerializer(read_only=True)
    user_id = serializers.PrimaryKeyRelatedField(
        queryset=User.objects.all(), 
        source='user', 
        write_only=True
    )
    book_id = serializers.PrimaryKeyRelatedField(
        queryset=Book.objects.all(), 
        source='book', 
        write_only=True
    )
    is_overdue = serializers.ReadOnlyField()
    
    class Meta:
        model = Lease
        fields = [
            'id', 'user', 'book', 'user_id', 'book_id',
            'start_date', 'due_date', 'returned', 'returned_date',
            'is_overdue'
        ]
        read_only_fields = ['id', 'start_date', 'due_date', 'is_overdue']


class LeaseCreateSerializer(serializers.ModelSerializer):
    """
    Specialized serializer for creating leases.
    """
    class Meta:
        model = Lease
        fields = ['user', 'book', 'returned']
        read_only_fields = []
    
    def validate(self, data):
        """
        Validate that the book has available copies.
        """
        book = data.get('book')
        if book and book.available_copies <= 0:
            raise serializers.ValidationError(
                f"No available copies of '{book.title}' to lease."
            )
        return data


class ReservationSerializer(serializers.ModelSerializer):
    """
    Serializer for Reservation model.
    Supports both authenticated users and guest users with contact information.
    """
    user = UserSerializer(read_only=True)
    book = BookSerializer(read_only=True)
    user_id = serializers.PrimaryKeyRelatedField(
        queryset=User.objects.all(), 
        source='user', 
        write_only=True,
        required=False,
        allow_null=True
    )
    book_id = serializers.PrimaryKeyRelatedField(
        queryset=Book.objects.all(), 
        source='book', 
        write_only=True
    )
    is_expired = serializers.ReadOnlyField()
    expires_at = serializers.ReadOnlyField()
    
    class Meta:
        model = Reservation
        fields = [
            'id', 'user', 'book', 'user_id', 'book_id',
            'first_name', 'last_name', 'email', 'phone_number', 'address',
            'created_at', 'is_fulfilled', 'is_expired', 'expires_at'
        ]
        read_only_fields = ['id', 'created_at', 'is_expired', 'expires_at']
    
    def validate(self, data):
        """Ensure either user_id or guest contact info is provided."""
        user = data.get('user')
        first_name = data.get('first_name')
        last_name = data.get('last_name')
        email = data.get('email')
        
        if not user and not (first_name and last_name and email):
            raise serializers.ValidationError(
                "Either user_id or guest contact information (first_name, last_name, email) must be provided."
            )
        
        return data
