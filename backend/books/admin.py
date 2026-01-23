from django.contrib import admin
from django.utils import timezone
from django.utils.html import format_html
from .models import Book, Lease, Reservation


@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    """
    Admin interface for Book model.
    Displays title, ISBN, and current availability.
    """
    list_display = ['title', 'author', 'isbn', 'total_copies', 'current_availability']
    search_fields = ['title', 'author', 'isbn']
    list_filter = ['created_at']
    readonly_fields = ['created_at', 'updated_at', 'cover_preview']
    
    def cover_preview(self, obj):
        """
        Display the book cover image in the admin details view.
        """
        if obj.cover:
            return format_html(
                '<img src="{}" style="max-width: 200px; max-height: 300px;" />',
                obj.cover.url
            )
        return "No cover image"
    
    cover_preview.short_description = 'Cover Preview'
    
    def current_availability(self, obj):
        """
        Custom column to display current availability status.
        """
        status = obj.current_status()
        available = obj.available_copies
        
        # Color code the status
        if 'On Loan' in status:
            color = 'orange'
        elif status == 'Reserved':
            color = 'blue'
        else:
            color = 'green'
        
        return format_html(
            '<span style="color: {}; font-weight: bold;">{}</span> ({}/{})',
            color, status, available, obj.total_copies
        )
    
    current_availability.short_description = 'Current Availability'


def mark_as_returned(modeladmin, request, queryset):
    """
    Custom admin action to mark selected leases as returned.
    Sets returned to True and records the returned date.
    """
    count = 0
    for lease in queryset.filter(returned=False):
        lease.returned = True
        lease.returned_date = timezone.now()
        lease.save()
        count += 1
    
    modeladmin.message_user(
        request,
        f'{count} lease(s) marked as returned successfully.'
    )

mark_as_returned.short_description = 'Mark as Returned'


@admin.register(Lease)
class LeaseAdmin(admin.ModelAdmin):
    """
    Admin interface for Lease model (Register).
    Displays book, user, due date, and status.
    """
    list_display = ['book', 'user', 'start_date', 'due_date', 'lease_status', 'returned']
    search_fields = ['user__email', 'user__username', 'book__isbn', 'book__title']
    list_filter = ['returned', 'start_date', 'due_date']
    readonly_fields = ['start_date', 'returned_date']
    date_hierarchy = 'start_date'
    actions = [mark_as_returned]
    
    fieldsets = (
        ('Lease Information', {
            'fields': ('user', 'book', 'start_date', 'due_date')
        }),
        ('Return Information', {
            'fields': ('returned', 'returned_date')
        }),
    )
    
    def lease_status(self, obj):
        """
        Custom column to display lease status (Overdue/Active/Returned).
        """
        if obj.returned:
            return format_html(
                '<span style="color: gray;">✓ Returned</span>'
            )
        elif obj.is_overdue:
            days_overdue = (timezone.now() - obj.due_date).days
            return format_html(
                '<span style="color: red; font-weight: bold;">⚠ Overdue ({} days)</span>',
                days_overdue
            )
        else:
            days_remaining = (obj.due_date - timezone.now()).days
            return format_html(
                '<span style="color: green;">✓ Active ({} days left)</span>',
                days_remaining
            )
    
    lease_status.short_description = 'Status'


class ExpiredFilter(admin.SimpleListFilter):
    """
    Custom filter for expired reservations.
    """
    title = 'expiration status'
    parameter_name = 'expired'
    
    def lookups(self, request, model_admin):
        return (
            ('expired', 'Expired'),
            ('active', 'Active'),
        )
    
    def queryset(self, request, queryset):
        from datetime import timedelta
        
        if self.value() == 'expired':
            # Reservations older than 3 days and not fulfilled
            three_days_ago = timezone.now() - timedelta(days=3)
            return queryset.filter(created_at__lt=three_days_ago, is_fulfilled=False)
        elif self.value() == 'active':
            # Reservations within 3 days or fulfilled
            three_days_ago = timezone.now() - timedelta(days=3)
            return queryset.filter(created_at__gte=three_days_ago) | queryset.filter(is_fulfilled=True)
        return queryset


@admin.register(Reservation)
class ReservationAdmin(admin.ModelAdmin):
    """
    Admin interface for Reservation model.
    Shows user, book, and expiration date with expired filter.
    """
    list_display = ['user', 'book', 'created_at', 'expiration_date', 'is_fulfilled', 'expired_status']
    search_fields = ['user__email', 'user__username', 'book__title', 'book__isbn']
    list_filter = [ExpiredFilter, 'is_fulfilled', 'created_at']
    readonly_fields = ['created_at', 'expiration_date']
    date_hierarchy = 'created_at'
    
    fieldsets = (
        ('Reservation Information', {
            'fields': ('user', 'book', 'created_at', 'expiration_date')
        }),
        ('Status', {
            'fields': ('is_fulfilled',)
        }),
    )
    
    def expiration_date(self, obj):
        """
        Display the expiration date (3 days after created_at).
        """
        return obj.expires_at
    
    expiration_date.short_description = 'Expires At'
    
    def expired_status(self, obj):
        """
        Custom column to show if reservation is expired.
        """
        if obj.is_fulfilled:
            return format_html('<span style="color: green;">✓ Fulfilled</span>')
        elif obj.is_expired:
            return format_html('<span style="color: red; font-weight: bold;">✗ Expired</span>')
        else:
            return format_html('<span style="color: blue;">⏳ Active</span>')
    
    expired_status.short_description = 'Status'
