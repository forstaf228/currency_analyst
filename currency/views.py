# views.py
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth import authenticate, login, logout
from django.db.models import Q
from .models import Currency, ExchangeRate, UserFavorite
from datetime import datetime, timedelta
import json

def home(request):
    """Главная страница с графиками"""
    # Получаем все валюты
    currencies = Currency.objects.all()
    
    # Если пользователь авторизован — показываем его избранное
    if request.user.is_authenticated:
        favorites = UserFavorite.objects.filter(user=request.user).values_list('currency_id', flat=True)
        selected_currencies = Currency.objects.filter(id__in=favorites)
    else:
        selected_currencies = currencies[:3]  # По умолчанию первые 3
    
    # Данные за последние 30 дней для каждой валюты
    end_date = datetime.now().date()
    start_date = end_date - timedelta(days=30)
    
    chart_data = {}
    for currency in selected_currencies:
        rates = ExchangeRate.objects.filter(
            currency=currency,
            date__gte=start_date,
            date__lte=end_date
        ).order_by('date')
        
        chart_data[currency.code] = {
            'dates': [r.date.strftime('%Y-%m-%d') for r in rates],
            'rates': [float(r.rate) for r in rates],
            'name': currency.name
        }
    
    context = {
        'currencies': currencies,
        'selected_currencies': selected_currencies,
        'chart_data': json.dumps(chart_data),
        'user': request.user,
    }
    return render(request, 'home.html', context)

def register_view(request):
    """Регистрация"""
    if request.method == 'POST':
        from django.contrib.auth.models import User
        username = request.POST['username']
        password = request.POST['password']
        User.objects.create_user(username=username, password=password)
        return redirect('login')
    return render(request, 'register.html')

def login_view(request):
    """Вход"""
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            return redirect('home')
    return render(request, 'login.html')

def logout_view(request):
    """Выход"""
    logout(request)
    return redirect('home')

@login_required
def favorites_view(request):
    """Управление избранными валютами"""
    if request.method == 'POST':
        # Добавляем в избранное
        currency_id = request.POST.get('currency_id')
        if currency_id:
            UserFavorite.objects.get_or_create(
                user=request.user,
                currency_id=currency_id
            )
        # Удаляем из избранного
        remove_id = request.POST.get('remove_id')
        if remove_id:
            UserFavorite.objects.filter(
                user=request.user,
                currency_id=remove_id
            ).delete()
    
    favorites = UserFavorite.objects.filter(user=request.user)
    favorite_ids = [f.currency_id for f in favorites]
    available = Currency.objects.exclude(id__in=favorite_ids)
    
    context = {
        'favorites': Currency.objects.filter(id__in=favorite_ids),
        'available': available,
    }
    return render(request, 'favorites.html', context)

def currency_detail(request, code):
    """Детальная страница валюты"""
    currency = Currency.objects.get(code=code)
    
    # Данные за последние 90 дней
    end_date = datetime.now().date()
    start_date = end_date - timedelta(days=90)
    
    rates = ExchangeRate.objects.filter(
        currency=currency,
        date__gte=start_date,
        date__lte=end_date
    ).order_by('date')
    
    # Простая аналитика
    if rates:
        rates_list = [float(r.rate) for r in rates]
        current = rates_list[-1]
        week_ago = rates_list[-7] if len(rates_list) >= 7 else rates_list[0]
        month_ago = rates_list[-30] if len(rates_list) >= 30 else rates_list[0]
        
        change_week = ((current - week_ago) / week_ago) * 100
        change_month = ((current - month_ago) / month_ago) * 100
    else:
        current = 0
        change_week = 0
        change_month = 0
    
    context = {
        'currency': currency,
        'rates': rates,
        'current': current,
        'change_week': change_week,
        'change_month': change_month,
        'chart_dates': json.dumps([r.date.strftime('%Y-%m-%d') for r in rates]),
        'chart_rates': json.dumps([float(r.rate) for r in rates]),
    }
    return render(request, 'currency_detail.html', context)