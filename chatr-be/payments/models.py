from django.db import models

# Create your models here.
class Payment(models.Model):
    booking= models.ForeignKey('bookings.Booking', on_delete=models.PROTECT, related_name="payments")	
    payment_reference= models.CharField(max_length=64, unique=True, null=True)	
    transaction_id= models.CharField(max_length=64, unique=True, null=True, db_index=True)	
    amount_paise= models.PositiveIntegerField() 
    currency= models.CharField(max_length=3, default='INR')	
    payment_method= models.CharField(max_length=20, default='upi')	
    status= models.CharField(max_length=10, choices=[('INITIATED', 'Initiated'), ('PENDING', 'Pending'), ('SUCCEEDED', 'Succeeded'), ('FAILED', 'Failed')], default='INITIATED')
    last_checked_at= models.DateTimeField(null=True)	
    check_count= models.PositiveIntegerField(default=0)	
    created_at= models.DateTimeField(auto_now_add=True)
    updated_at= models.DateTimeField(auto_now=True)


    def __str__(self):
        return self.payment_reference or f'Payment {self.pk}'