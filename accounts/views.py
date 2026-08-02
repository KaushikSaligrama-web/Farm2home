from django.shortcuts import render, redirect
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from products.models import Farmer, FarmersOrganization
from delivery.models import DeliveryBoy
from .models import Customer          # ← added


def welcome(request):
    return render(request, 'welcome.html')


def register(request):
    if request.method == 'POST':
        username = request.POST['username']
        email = request.POST['email']
        password = request.POST['password']
        role = request.POST['role']
        phone = request.POST.get('phone', '')

        if User.objects.filter(username=username).exists():
            messages.error(request, 'Username already exists')
            return redirect('register')

        user = User.objects.create_user(username=username, email=email, password=password)

        if role == 'farmer':
            Farmer.objects.create(
                user=user,
                farm_name=request.POST.get('farm_name', username),
                phone=phone,
                address=request.POST.get('address', '')
            )
        elif role == 'delivery':
            DeliveryBoy.objects.create(
                user=user,
                phone=phone,
                vehicle_number=request.POST.get('vehicle_number', '')
            )
        else:
            # For Customer
            Customer.objects.create(user=user, phone=phone)

        messages.success(request, 'Registration successful! Please login.')
        return redirect('login')

    return render(request, 'accounts/register.html')


def login_view(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']

        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            return redirect('home')
        else:
            messages.error(request, 'Invalid username or password')
            return redirect('login')

    return render(request, 'accounts/login.html')


def logout_view(request):
    logout(request)
    return redirect('welcome')