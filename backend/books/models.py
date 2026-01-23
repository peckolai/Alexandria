from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from datetime import timedelta


class Book(models.Model):
    """
    Represents a book in the library system.
    """
    title = models.CharField(max_length=255)
    author = models.CharField(max_length=255)
    isbn = models.CharField(max_length=13, unique=True)
    summary = models.TextField(blank=True)
    cover = models.ImageField(upload_to='book_covers/', blank=True, null=True)
    total_copies = models.PositiveIntegerField(default=1)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['title']
    
    def __str__(self):
        return f"{self.title} by {self.author}"
    
    @property
    def available_copies(self):
        """Returns the number of available copies (not currently leased)."""
        active_leases = self.leases.filter(returned=False).count()
        return max(0, self.total_copies - active_leases)
    
    def current_status(self):
        """
        Returns the current status of the book:
        - 'Available' if there are copies available
        - 'On Loan' with due date if all copies are leased
        - 'Reserved' if there's an active reservation
        """
        # Check for active reservations (not expired)
        active_reservations = self.reservations.filter(
            is_fulfilled=False,
            created_at__gte=timezone.now() - timedelta(days=3)
        )
        
        if active_reservations.exists():
            return 'Reserved'
        
        # Check for active leases
        active_leases = self.leases.filter(returned=False).order_by('due_date')
        
        if active_leases.exists():
            if self.available_copies > 0:
                return 'Available'
            else:
                # All copies are on loan, return earliest due date
                earliest_due = active_leases.first().due_date
                return f'On Loan (due {earliest_due.strftime("%Y-%m-%d")})'
        
        return 'Available'


class Lease(models.Model):
    """
    Represents a book lease (checkout) by a user.
    """
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='leases')
    book = models.ForeignKey(Book, on_delete=models.CASCADE, related_name='leases')
    start_date = models.DateTimeField(auto_now_add=True)
    due_date = models.DateTimeField()
    returned = models.BooleanField(default=False)
    returned_date = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        ordering = ['-start_date']
    
    def save(self, *args, **kwargs):
        # Set due_date to exactly 30 days from start_date if not provided
        if not self.due_date:
            if self.start_date:
                self.due_date = self.start_date + timedelta(days=30)
            else:
                now = timezone.now()
                self.start_date = now
                self.due_date = now + timedelta(days=30)
        super().save(*args, **kwargs)
    
    def __str__(self):
        return f"{self.user.username} - {self.book.title}"
    
    @property
    def is_overdue(self):
        """Returns True if the lease is overdue and not returned."""
        if self.returned:
            return False
        return timezone.now() > self.due_date


class Reservation(models.Model):
    """
    Represents a reservation for a book by a user.
    Reservations expire after 3 days.
    Can be made by authenticated users or guest users (with contact info).
    """
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='reservations', null=True, blank=True)
    book = models.ForeignKey(Book, on_delete=models.CASCADE, related_name='reservations')
    
    # Guest user information (for non-authenticated users)
    first_name = models.CharField(max_length=100, blank=True)
    last_name = models.CharField(max_length=100, blank=True)
    email = models.EmailField(blank=True)
    phone_number = models.CharField(max_length=20, blank=True)
    address = models.TextField(blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    is_fulfilled = models.BooleanField(default=False)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        if self.user:
            return f"{self.user.username} - {self.book.title} (Reserved)"
        else:
            return f"{self.first_name} {self.last_name} - {self.book.title} (Reserved)"
    
    @property
    def is_expired(self):
        """Returns True if the reservation is older than 3 days and not fulfilled."""
        if self.is_fulfilled:
            return False
        expiry_date = self.created_at + timedelta(days=3)
        return timezone.now() > expiry_date
    
    @property
    def expires_at(self):
        """Returns the expiration datetime for this reservation."""
        return self.created_at + timedelta(days=3)
