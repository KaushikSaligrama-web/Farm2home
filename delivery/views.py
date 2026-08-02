from .utils import send_whatsapp_message
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from .models import DeliveryBoy, DeliveryAssignment
from orders.models import Order

@login_required
def delivery_dashboard(request):
    try:
        delivery_boy = DeliveryBoy.objects.get(user=request.user)
    except DeliveryBoy.DoesNotExist:
        messages.error(request, 'You are not registered as a Delivery Boy')
        return redirect('home')

    # Orders that are confirmed but not yet assigned
    available_orders = Order.objects.filter(status='CONFIRMED').exclude(
        id__in=DeliveryAssignment.objects.values_list('order_id', flat=True)
    )

    # Orders assigned to this delivery boy
    my_assignments = DeliveryAssignment.objects.filter(delivery_boy=delivery_boy).select_related('order')

    return render(request, 'delivery/dashboard.html', {
        'delivery_boy': delivery_boy,
        'available_orders': available_orders,
        'my_assignments': my_assignments
    })


@login_required
def accept_order(request, order_id):
    try:
        delivery_boy = DeliveryBoy.objects.get(user=request.user)
        order = Order.objects.get(id=order_id, status='CONFIRMED')
    except (DeliveryBoy.DoesNotExist, Order.DoesNotExist):
        messages.error(request, 'Order not available')
        return redirect('delivery_dashboard')

    # Create assignment
    DeliveryAssignment.objects.create(
        order=order,
        delivery_boy=delivery_boy
    )

    # Update order status
    order.status = 'OUT_FOR_DELIVERY'
    order.save()

    messages.success(request, f'You have accepted Order #{order.id}')
    return redirect('delivery_dashboard')


@login_required
def place_order(request, product_id):
    product = get_object_or_404(Product, id=product_id, is_available=True)

    if request.method == 'POST':
        quantity = Decimal(request.POST.get('quantity'))
        delivery_address = request.POST.get('delivery_address')
        phone = request.POST.get('phone', '').strip()

        if quantity <= 0:
            messages.error(request, 'Quantity must be greater than 0')
            return redirect('place_order', product_id=product.id)

        if quantity > product.quantity_available:
            messages.error(request, 'Not enough quantity available')
            return redirect('place_order', product_id=product.id)

        if len(phone) != 10 or not phone.isdigit():
            messages.error(request, 'Please enter a valid 10-digit phone number')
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
            status='CONFIRMED'
        )

        # Reduce product quantity
        product.quantity_available -= quantity
        product.save()

        # ========== SEND ORDER RECEIVED SMS ==========
        try:
            print("\n" + "="*50)
            print("Sending SMS to phone number →", phone)
            
            result = send_order_received_sms(
                phone=phone,
                order_id=order.id,
                product_name=product.name
            )
            
            print("Fast2SMS Response →", result)
            print("="*50 + "\n")
        except Exception as e:
            print("SMS Error →", e)
        # ============================================

        messages.success(request, f'Order placed successfully! Order ID: #{order.id}')
        return redirect('my_orders')

    return render(request, 'orders/place_order.html', {'product': product})