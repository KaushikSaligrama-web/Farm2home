from django.contrib import admin
from .models import FarmersOrganization, Farmer, Product

admin.site.register(FarmersOrganization)
admin.site.register(Farmer)
admin.site.register(Product)