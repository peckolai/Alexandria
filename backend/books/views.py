from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, IsAdminUser
from django.utils import timezone
from datetime import timedelta

from .models import Book, Lease, Reservation
from .serializers import (
    BookSerializer, 
    LeaseSerializer, 
    LeaseCreateSerializer,
    ReservationSerializer
)


class IsAdminOrReadOnly(IsAuthenticated):
    """
    Custom permission to allow read-only access to authenticated users,
    but only allow admins to create, update, or delete.
    """
    def has_permission(self, request, view):
        # Allow safe methods (GET, HEAD, OPTIONS) for all users (even unauthenticated)
        if request.method in ['GET', 'HEAD', 'OPTIONS']:
            return True
        
        # Only allow admins for unsafe methods
        return request.user and request.user.is_authenticated and request.user.is_staff


class AllowGuestReservations(IsAuthenticated):
    """
    Custom permission to allow unauthenticated users to create reservations,
    but require authentication for other operations.
    """
    def has_permission(self, request, view):
        # Allow GET, HEAD, OPTIONS for all users
        if request.method in ['GET', 'HEAD', 'OPTIONS']:
            return True
        
        # Allow POST (create) for all users including unauthenticated
        if request.method == 'POST':
            return True
        
        # For other methods (PUT, PATCH, DELETE), require admin
        return request.user and request.user.is_authenticated and request.user.is_staff


class BookViewSet(viewsets.ModelViewSet):
    """
    ViewSet for Book model.
    Anyone can view books (List/Retrieve).
    Only admins can create, update, or delete books.
    """
    queryset = Book.objects.all().select_related().prefetch_related('leases', 'reservations')
    serializer_class = BookSerializer
    permission_classes = [IsAdminOrReadOnly]
    
    @action(detail=True, methods=['get'])
    def check_availability(self, request, pk=None):
        """
        Custom action to check book availability.
        Returns available copies and active leases information.
        """
        book = self.get_object()
        active_leases = book.leases.filter(returned=False)
        
        return Response({
            'book_id': book.id,
            'title': book.title,
            'total_copies': book.total_copies,
            'available_copies': book.available_copies,
            'active_leases_count': active_leases.count(),
            'current_status': book.current_status(),
        })


class LeaseViewSet(viewsets.ModelViewSet):
    """
    ViewSet for Lease model.
    Only admins can create, update, or delete leases.
    Due date is automatically set to 30 days from creation.
    """
    queryset = Lease.objects.all()
    permission_classes = [IsAdminUser]
    
    def get_serializer_class(self):
        """
        Use different serializers for create vs other actions.
        """
        if self.action == 'create':
            return LeaseCreateSerializer
        return LeaseSerializer
    
    def get_queryset(self):
        """
        Filter queryset based on query parameters.
        """
        queryset = Lease.objects.all().select_related('user', 'book')
        
        # Filter by user
        user_id = self.request.query_params.get('user', None)
        if user_id:
            queryset = queryset.filter(user_id=user_id)
        
        # Filter by book
        book_id = self.request.query_params.get('book', None)
        if book_id:
            queryset = queryset.filter(book_id=book_id)
        
        # Filter by returned status
        returned = self.request.query_params.get('returned', None)
        if returned is not None:
            queryset = queryset.filter(returned=returned.lower() == 'true')
        
        return queryset
    
    def perform_create(self, serializer):
        """
        Automatically set due_date to 30 days from today when creating a lease.
        """
        serializer.save(
            start_date=timezone.now(),
            due_date=timezone.now() + timedelta(days=30)
        )
    
    @action(detail=True, methods=['post'], permission_classes=[IsAdminUser])
    def return_book(self, request, pk=None):
        """
        Custom action to mark a lease as returned.
        """
        lease = self.get_object()
        
        if lease.returned:
            return Response(
                {'error': 'This book has already been returned.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        lease.returned = True
        lease.returned_date = timezone.now()
        lease.save()
        
        serializer = self.get_serializer(lease)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'], permission_classes=[IsAdminUser])
    def overdue(self, request):
        """
        Get all overdue leases (not returned and past due date).
        """
        overdue_leases = self.get_queryset().filter(
            returned=False,
            due_date__lt=timezone.now()
        )
        serializer = self.get_serializer(overdue_leases, many=True)
        return Response(serializer.data)


class ReservationViewSet(viewsets.ModelViewSet):
    """
    ViewSet for Reservation model.
    Allows unauthenticated users to create reservations with contact information.
    Admins can manage all reservations.
    """
    queryset = Reservation.objects.all()
    serializer_class = ReservationSerializer
    permission_classes = [AllowGuestReservations]
    
    def get_queryset(self):
        """
        Admins can see all reservations.
        Authenticated non-admin users can see their own reservations.
        Unauthenticated users cannot list reservations.
        """
        queryset = Reservation.objects.all().select_related('user', 'book')
        
        if not self.request.user.is_authenticated:
            return Reservation.objects.none()
        
        if not self.request.user.is_staff:
            queryset = queryset.filter(user=self.request.user)
        
        # Filter out expired reservations by default
        exclude_expired = self.request.query_params.get('exclude_expired', 'false')
        if exclude_expired.lower() == 'true':
            three_days_ago = timezone.now() - timedelta(days=3)
            queryset = queryset.filter(created_at__gte=three_days_ago)
        
        return queryset
    
    def perform_create(self, serializer):
        """
        Save the reservation. If user is authenticated and not admin, set user automatically.
        Otherwise, guest information should be in the request data.
        """
        if self.request.user.is_authenticated and not self.request.user.is_staff:
            serializer.save(user=self.request.user)
        else:
            serializer.save()
    
    @action(detail=True, methods=['post'], permission_classes=[IsAdminUser])
    def fulfill(self, request, pk=None):
        """
        Mark a reservation as fulfilled (typically when creating a lease).
        """
        reservation = self.get_object()
        
        if reservation.is_fulfilled:
            return Response(
                {'error': 'This reservation has already been fulfilled.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        if reservation.is_expired:
            return Response(
                {'error': 'This reservation has expired.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        reservation.is_fulfilled = True
        reservation.save()
        
        serializer = self.get_serializer(reservation)
        return Response(serializer.data)
