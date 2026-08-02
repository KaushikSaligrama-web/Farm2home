from django.urls import path
from . import views

urlpatterns = [
    path('place/<int:product_id>/', views.place_order, name='place_order'),
    path('my-orders/', views.my_orders, name='my_orders'),

    # Delivery Boy
    path('delivery/', views.delivery_dashboard, name='delivery_dashboard'),
    path('delivery/map/<int:order_id>/', views.delivery_map, name='delivery_map'),
    path('delivery/update-location/<int:order_id>/', views.update_boy_location, name='update_boy_location'),

    # OTP + Delivery Confirmation
    path('mark-delivered/<int:order_id>/', views.mark_as_delivered, name='mark_as_delivered'),
    path('verify-otp/<int:order_id>/', views.verify_otp, name='verify_otp'),
]