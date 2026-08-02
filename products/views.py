from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Product, Farmer


def home(request):
    products = Product.objects.filter(is_available=True)
    return render(request, 'home.html', {'products': products})


@login_required
def farmer_dashboard(request):
    try:
        farmer = Farmer.objects.get(user=request.user)
        products = Product.objects.filter(farmer=farmer)
        return render(request, 'products/farmer_dashboard.html', {
            'farmer': farmer,
            'products': products
        })
    except Farmer.DoesNotExist:
        messages.error(request, 'You are not registered as a Farmer')
        return redirect('home')


@login_required
def add_product(request):
    try:
        farmer = Farmer.objects.get(user=request.user)
    except Farmer.DoesNotExist:
        messages.error(request, 'You are not registered as a Farmer')
        return redirect('home')

    if request.method == 'POST':
        name = request.POST['name']
        price = request.POST['price']
        quantity = request.POST['quantity']
        image = request.FILES.get('image')

        Product.objects.create(
            farmer=farmer,
            name=name,
            price_per_kg=price,
            quantity_available=quantity,
            image=image
        )
        messages.success(request, 'Product added successfully!')
        return redirect('farmer_dashboard')

    return render(request, 'products/add_product.html')


@login_required
def edit_product(request, product_id):
    try:
        farmer = Farmer.objects.get(user=request.user)
        product = Product.objects.get(id=product_id, farmer=farmer)
    except (Farmer.DoesNotExist, Product.DoesNotExist):
        messages.error(request, 'Product not found or you do not have permission')
        return redirect('farmer_dashboard')

    if request.method == 'POST':
        product.name = request.POST['name']
        product.price_per_kg = request.POST['price']
        product.quantity_available = request.POST['quantity']
        
        if request.FILES.get('image'):
            product.image = request.FILES.get('image')
            
        product.save()
        messages.success(request, 'Product updated successfully!')
        return redirect('farmer_dashboard')

    return render(request, 'products/edit_product.html', {'product': product})


@login_required
def delete_product(request, product_id):
    try:
        farmer = Farmer.objects.get(user=request.user)
        product = Product.objects.get(id=product_id, farmer=farmer)
        product.delete()
        messages.success(request, 'Product deleted successfully!')
    except (Farmer.DoesNotExist, Product.DoesNotExist):
        messages.error(request, 'Product not found')
    
    return redirect('farmer_dashboard')