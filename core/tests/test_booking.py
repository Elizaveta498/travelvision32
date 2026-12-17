from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth.models import User
from core.models import Tour, Booking


class BookingIntegrationTest(TestCase):
    """Полный цикл бронирования: от заполнения формы до записи в БД."""

    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(username='buyer', password='buyer12345')
        self.tour = Tour.objects.create(
            name='Дубай', country='ОАЭ', price_per_night=120.00
        )

    def test_full_booking_cycle(self):
        """Проверяем: логин -> форма -> бронь в БД -> отображение в кабинете."""
        # 1. Логинимся
        self.client.login(username='buyer', password='buyer12345')

        # 2. Открываем форму — 200
        response = self.client.get(reverse('booking_create', args=[self.tour.id]))
        self.assertEqual(response.status_code, 200)

        # 3. Отправляем данные
        before_count = Booking.objects.count()
        response = self.client.post(
            reverse('booking_create', args=[self.tour.id]),
            {'tourists': 3, 'nights': 4}
        )
        self.assertEqual(response.status_code, 302)

        # 4. Проверяем БД
        after_count = Booking.objects.count()
        self.assertEqual(after_count, before_count + 1)

        booking = Booking.objects.first()
        self.assertEqual(booking.total_price, 120.00 * 3 * 4)  # 1440
        self.assertEqual(booking.user, self.user)
        self.assertEqual(booking.tour, self.tour)

        # 5. Бронь видна на странице "Мои брони"
        response = self.client.get(reverse('my_bookings'))
        self.assertContains(response, 'Дубай')

    def test_invalid_booking_data(self):
        """Если введены отрицательные числа — бронь не создается."""
        self.client.login(username='buyer', password='buyer12345')
        response = self.client.post(
            reverse('booking_create', args=[self.tour.id]),
            {'tourists': -2, 'nights': 0}
        )
        self.assertEqual(Booking.objects.count(), 0)