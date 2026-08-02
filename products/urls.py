from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('farmer/dashboard/', views.farmer_dashboard, name='farmer_dashboard'),
    path('farmer/add-product/', views.add_product, name='add_product'),
    path('farmer/edit-product/<int:product_id>/', views.edit_product, name='edit_product'),
    path('farmer/delete-product/<int:product_id>/', views.delete_product, name='delete_product'),
]