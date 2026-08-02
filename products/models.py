from django.db import models
from django.contrib.auth.models import User

class FarmersOrganization(models.Model):
    name = models.CharField(max_length=100)
    commission_percentage = models.DecimalField(max_digits=5, decimal_places=2, default=5.00)
    bank_account = models.CharField(max_length=50, blank=True)
    ifsc = models.CharField(max_length=20, blank=True)

    def __str__(self):
        return self.name


class Farmer(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    farm_name = models.CharField(max_length=100)
    phone = models.CharField(max_length=15)
    address = models.TextField()
    organization = models.ForeignKey(FarmersOrganization, on_delete=models.SET_NULL, null=True, blank=True)

    def __str__(self):
        return self.farm_name


class Product(models.Model):
    farmer = models.ForeignKey(Farmer, on_delete=models.CASCADE)
    name = models.CharField(max_length=100)
    price_per_kg = models.DecimalField(max_digits=8, decimal_places=2)
    quantity_available = models.DecimalField(max_digits=8, decimal_places=2)
    image = models.ImageField(upload_to='products/', blank=True, null=True)
    is_available = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} - {self.farmer.farm_name}"