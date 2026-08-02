from django.db import models
from django.contrib.auth.models import User
from products.models import Product

class Order(models.Model):
    STATUS_CHOICES = [
        ('PENDING', 'Pending'),
        ('CONFIRMED', 'Confirmed'),
        ('OUT_FOR_DELIVERY', 'Out for Delivery'),
        ('DELIVERED', 'Delivered'),
        ('CANCELLED', 'Cancelled'),
    ]

    customer = models.ForeignKey(User, on_delete=models.CASCADE)
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.DecimalField(max_digits=8, decimal_places=2)
    total_amount = models.DecimalField(max_digits=10, decimal_places=2)
    farmer_amount = models.DecimalField(max_digits=10, decimal_places=2)
    organization_commission = models.DecimalField(max_digits=10, decimal_places=2)
    delivery_address = models.TextField()
    expected_delivery_date = models.DateField(null=True, blank=True)   # ← NEW FIELD
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='PENDING')
    payment_id = models.CharField(max_length=100, blank=True)
    ordered_at = models.DateTimeField(auto_now_add=True)

    # ========== MAP FIELDS ==========
    delivery_boy = models.ForeignKey(
        User, 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True, 
        related_name='deliveries'
    )
    delivery_lat = models.FloatField(null=True, blank=True)
    delivery_lng = models.FloatField(null=True, blank=True)
    boy_lat = models.FloatField(null=True, blank=True)
    boy_lng = models.FloatField(null=True, blank=True)

    # ========== OTP FIELD ==========
    otp = models.CharField(max_length=6, blank=True, null=True)

    # ========== CUSTOMER PHONE (for WhatsApp) ==========
    customer_phone = models.CharField(max_length=15, blank=True)   # ← also added for easy WhatsApp

    def __str__(self):
        return f"Order #{self.id} - {self.customer.username}"