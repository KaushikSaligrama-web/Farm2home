from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from decimal import Decimal
from products.models import Product
from .models import Order
from .whatsapp import send_order_received_whatsapp, send_order_otp_whatsapp
import json
import random


def generate_otp():
    return str(random.randint(1000, 9999))


@login_required
def place_order(request, product_id):
    product = get_object_or_404(Product, id=product_id, is_available=True)

    if request.method == 'POST':
        quantity = Decimal(request.POST.get('quantity'))
        delivery_address = request.POST.get('delivery_address')
        customer_phone = request.POST.get('phone', '').strip()
        expected_delivery_date = request.POST.get('expected_delivery_date')

        if quantity <= 0:
            messages.error(request, 'Quantity must be greater than 0')
            return redirect('place_order', product_id=product.id)

        if quantity > product.quantity_available:
            messages.error(request, 'Not enough quantity available')
            return redirect('place_order', product_id=product.id)

        if not customer_phone:
            messages.error(request, 'Please enter WhatsApp number')
            return redirect('place_order', product_id=product.id)

        # Calculate amounts
        total_amount = product.price_per_kg * quantity

        commission_percent = Decimal('5.00')
        if product.farmer.organization:
            commission_percent = product.farmer.organization.commission_percentage

        organization_commission = (total_amount * commission_percent) / Decimal('100')
        farmer_amount = total_amount - organization_commission

        # Create Order
        order = Order.objects.create(
            customer=request.user,
            product=product,
            quantity=quantity,
            total_amount=total_amount,
            farmer_amount=farmer_amount,
            organization_commission=organization_commission,
            delivery_address=delivery_address,
            expected_delivery_date=expected_delivery_date,
            customer_phone=customer_phone,
            status='CONFIRMED'
        )

        # Reduce product quantity
        product.quantity_available -= quantity
        product.save()

        # ========== SEND ORDER RECEIVED WHATSAPP ==========
        try:
            print("\n" + "="*50)
            print("TRYING TO SEND WHATSAPP")
            print("Phone number →", customer_phone)
            print("Order ID →", order.id)
            print("Delivery Date →", expected_delivery_date)
            
            result = send_order_received_whatsapp(
                phone=customer_phone,
                order_id=order.id,
                product_name=product.name,
                delivery_date=expected_delivery_date
            )
            
            print("WhatsApp Result →", result)
            print("="*50 + "\n")
        except Exception as e:
            print("\nWhatsApp EXCEPTION →", e)
            print("="*50 + "\n")
        # ==================================================

        messages.success(request, f'Order placed successfully! Order ID: #{order.id}')
        return redirect('my_orders')

    return render(request, 'orders/place_order.html', {'product': product})


@login_required
def my_orders(request):
    orders = Order.objects.filter(customer=request.user).order_by('-ordered_at')
    return render(request, 'orders/my_orders.html', {'orders': orders})


# ==================== DELIVERY BOY VIEWS ====================

@login_required
def delivery_dashboard(request):
    orders = Order.objects.filter(
        delivery_boy=request.user
    ).exclude(status='DELIVERED').order_by('-ordered_at')
    
    return render(request, 'orders/delivery_dashboard.html', {'orders': orders})


@login_required
def delivery_map(request, order_id):
    order = get_object_or_404(Order, id=order_id, delivery_boy=request.user)
    return render(request, 'orders/delivery_map.html', {'order': order})


@login_required
def update_boy_location(request, order_id):
    if request.method == 'POST':
        order = get_object_or_404(Order, id=order_id, delivery_boy=request.user)
        try:
            data = json.loads(request.body)
            order.boy_lat = data.get('lat')
            order.boy_lng = data.get('lng')
            order.save()
            return JsonResponse({'status': 'success'})
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=400)
    
    return JsonResponse({'error': 'Invalid request'}, status=400)


# ==================== OTP + DELIVERY CONFIRMATION ====================

@login_required
def mark_as_delivered(request, order_id):
    order = get_object_or_404(Order, id=order_id, delivery_boy=request.user)

    otp = generate_otp()
    order.otp = otp
    order.status = 'OUT_FOR_DELIVERY'
    order.save()

    # Send OTP on WhatsApp
    try:
        if order.customer_phone:
            result = send_order_otp_whatsapp(
                phone=order.customer_phone,
                order_id=order.id,
                otp=otp
            )
            print("OTP WhatsApp Result →", result)
    except Exception as e:
        print("OTP WhatsApp Error:", e)

    messages.success(request, f"OTP has been sent to customer. OTP: {otp}")
    return redirect('verify_otp', order_id=order.id)


@login_required
def verify_otp(request, order_id):
    order = get_object_or_404(Order, id=order_id, delivery_boy=request.user)

    if request.method == 'POST':
        entered_otp = request.POST.get('otp')

        if entered_otp == order.otp:
            order.status = 'DELIVERED'
            order.otp = ''
            order.save()
            messages.success(request, "Order successfully marked as Delivered!")
            return redirect('delivery_dashboard')
        else:
            messages.error(request, "Invalid OTP. Please try again.")

    return render(request, 'orders/verify_otp.html', {'order': order})