from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm
from django.contrib import messages
from .forms import RegisterForm
from decimal import Decimal
from django.db.models import Q
from .models import Tour, Booking


def home(request):
    """Главная страница. Фильтрация, поиск, cookies."""
    tours = Tour.objects.filter(is_active=True)

    country = request.GET.get('country')
    max_price = request.GET.get('max_price')
    search = request.GET.get('search')

    if country:
        tours = tours.filter(country__icontains=country)
    if max_price:
        try:
            tours = tours.filter(price_per_night__lte=Decimal(max_price))
        except ValueError:
            pass
    if search:
        tours = tours.filter(Q(name__icontains=search) | Q(description__icontains=search))

    last_tour_id = request.COOKIES.get('last_tour_id')
    last_tour = None
    if last_tour_id:
        try:
            last_tour = Tour.objects.get(id=last_tour_id)
        except Tour.DoesNotExist:
            pass

    response = render(request, 'core/home.html', {
        'tours': tours,
        'last_tour': last_tour,
        'search_query': search or '',
    })

    viewed_tour_id = request.GET.get('viewed_tour')
    if viewed_tour_id:
        response.set_cookie('last_tour_id', viewed_tour_id, max_age=30*24*3600)

    return response


def register_view(request):
    """Страница регистрации"""
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('home')
    else:
        form = RegisterForm()
    return render(request, 'core/register.html', {'form': form})


def login_view(request):
    """Страница входа"""
    if request.method == 'POST':
        form = AuthenticationForm(data=request.POST)
        if form.is_valid():
            login(request, form.get_user())
            return redirect('home')
    else:
        form = AuthenticationForm()
    return render(request, 'core/login.html', {'form': form})


def logout_view(request):
    """Выход из аккаунта"""
    logout(request)
    return redirect('home')


@login_required
def booking_create(request, tour_id):
    """Создание бронирования (только для авторизованных)"""
    tour = get_object_or_404(Tour, id=tour_id, is_active=True)

    if request.method == 'POST':
        tourists = int(request.POST.get('tourists', 1))
        nights = int(request.POST.get('nights', 1))
        check_in_date = request.POST.get('check_in')

        if tourists < 1 or nights < 1:
            messages.error(request, 'Количество туристов и ночей должно быть больше нуля.')
        else:
            total = tour.price_per_night * tourists * nights
            Booking.objects.create(
                user=request.user,
                tour=tour,
                check_in=check_in_date,
                tourists_count=tourists,
                nights=nights,
                total_price=total
            )
            messages.success(request, f'Тур "{tour.name}" успешно забронирован!')
            return redirect('my_bookings')

    return render(request, 'core/booking_form.html', {'tour': tour})


@login_required
def my_bookings(request):
    """Список броней пользователя (select_related для N+1)."""
    bookings = (
        Booking.objects
        .filter(user=request.user)
        .select_related('tour')
        .order_by('-created_at')
    )
    return render(request, 'core/my_bookings.html', {'bookings': bookings})


@login_required
def booking_update(request, booking_id):
    """Редактирование брони (только своей)."""
    booking = get_object_or_404(Booking, id=booking_id, user=request.user)

    if request.method == 'POST':
        tourists = int(request.POST.get('tourists', booking.tourists_count))
        nights = int(request.POST.get('nights', booking.nights))
        check_in_date = request.POST.get('check_in', booking.check_in)

        if tourists < 1 or nights < 1:
            messages.error(request, 'Количество туристов и ночей должно быть больше нуля.')
        else:
            booking.tourists_count = tourists
            booking.nights = nights
            booking.check_in = check_in_date
            booking.total_price = booking.tour.price_per_night * tourists * nights
            booking.save()
            messages.success(request, 'Бронь обновлена!')
            return redirect('my_bookings')

    return render(request, 'core/booking_update.html', {'booking': booking})


@login_required
def booking_delete(request, booking_id):
    """Удаление брони (только своей)."""
    booking = get_object_or_404(Booking, id=booking_id, user=request.user)
    if request.method == 'POST':
        booking.delete()
        messages.success(request, 'Бронь удалена.')
        return redirect('my_bookings')
    return render(request, 'core/booking_delete.html', {'booking': booking})