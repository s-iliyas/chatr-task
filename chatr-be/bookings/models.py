from django.db import models
import uuid

# Create your models here.
class Booking(models.Model):
    reference = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    user=models.ForeignKey('accounts.User', on_delete=models.PROTECT, related_name='bookings')
    route=models.ForeignKey('routes.Route', on_delete=models.PROTECT)
    boarding_stop=models.ForeignKey('routes.Stop', on_delete=models.PROTECT, related_name='boarding_bookings')
    destination_stop=models.ForeignKey('routes.Stop', on_delete=models.PROTECT, related_name='destination_bookings')
    fare_paise=models.PositiveIntegerField()
    status=models.CharField(max_length=10, choices=[('PENDING', 'Pending'), ('CONFIRMED', 'Confirmed'), ('FAILED', 'Failed')], default='PENDING')
    created_at=models.DateTimeField(auto_now_add=True)
    updated_at=models.DateTimeField(auto_now=True)

    def __str__(self):
        return str(self.reference)