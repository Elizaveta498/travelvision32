from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth.models import User
from core.models import Tour, Booking


class ViewTestCase(TestCase):
    """Тесты HTTP-ответов, редиректов и CRUD."""

    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(username='testuser', password='testpass123')
        self.tour = Tour.objects.create(
            name='Пхукет', country='Таиланд', price_per_night=85.00
        )

    def test_home_page_status(self):
        response = self.client.get(reverse('home'))
        self.assertEqual(response.status_code, 200)

    def test_login_redirect(self):
        response = self.client.post(reverse('login'), {
            'username': 'testuser', 'password': 'testpass123'
        })
        self.assertEqual(response.status_code, 302)

    def test_booking_create_redirect(self):
        self.client.login(username='testuser', password='testpass123')
        response = self.client.post(
            reverse('booking_create', args=[self.tour.id]),
            {'tourists': 2, 'nights': 3}
        )
        self.assertEqual(response.status_code, 302)

    def test_booking_creates_db_record(self):
        self.client.login(username='testuser', password='testpass123')
        self.assertEqual(Booking.objects.count(), 0)
        self.client.post(
            reverse('booking_create', args=[self.tour.id]),
            {'tourists': 2, 'nights': 3}
        )
        self.assertEqual(Booking.objects.count(), 1)

    def test_booking_nonexistent_tour_404(self):
        self.client.login(username='testuser', password='testpass123')
        response = self.client.get(reverse('booking_create', args=[9999]))
        self.assertEqual(response.status_code, 404)

    def test_booking_update(self):
        """Пользователь может обновить свою бронь."""
        self.client.login(username='testuser', password='testpass123')
        booking = Booking.objects.create(
            user=self.user, tour=self.tour,
            tourists_count=1, nights=1, total_price=85
        )
        response = self.client.post(
            reverse('booking_update', args=[booking.id]),
            {'tourists': 3, 'nights': 2}
        )
        self.assertEqual(response.status_code, 302)
        booking.refresh_from_db()
        self.assertEqual(booking.tourists_count, 3)
        self.assertEqual(booking.nights, 2)

    def test_booking_delete(self):
        """Пользователь может удалить свою бронь."""
        self.client.login(username='testuser', password='testpass123')
        booking = Booking.objects.create(
            user=self.user, tour=self.tour,
            tourists_count=1, nights=1, total_price=85
        )
        response = self.client.post(reverse('booking_delete', args=[booking.id]))
        self.assertEqual(response.status_code, 302)
        self.assertEqual(Booking.objects.count(), 0)


class SearchAndCookieTestCase(TestCase):
    """Тесты поиска, фильтрации и cookies."""

    def setUp(self):
        self.client = Client()
        Tour.objects.create(name='Пхукет', country='Таиланд', price_per_night=85)
        Tour.objects.create(name='Рим', country='Италия', price_per_night=140)
        Tour.objects.create(name='Дубай', country='ОАЭ', price_per_night=120)

    def test_search_by_name(self):
        response = self.client.get(reverse('home'), {'search': 'Пхукет'})
        html = response.content.decode('utf-8')
        self.assertIn('<h3 style="margin-bottom: 5px;">Пхукет</h3>', html)
        self.assertNotIn('<h3 style="margin-bottom: 5px;">Рим</h3>', html)

    def test_filter_by_country(self):
        response = self.client.get(reverse('home'), {'country': 'Италия'})
        html = response.content.decode('utf-8')
        self.assertIn('<h3 style="margin-bottom: 5px;">Рим</h3>', html)
        self.assertNotIn('<h3 style="margin-bottom: 5px;">Пхукет</h3>', html)

    def test_filter_by_max_price(self):
        response = self.client.get(reverse('home'), {'max_price': 100})
        html = response.content.decode('utf-8')
        self.assertIn('<h3 style="margin-bottom: 5px;">Пхукет</h3>', html)
        self.assertNotIn('<h3 style="margin-bottom: 5px;">Рим</h3>', html)

    def test_cookie_set_after_view(self):
        tour = Tour.objects.get(name='Пхукет')
        response = self.client.get(reverse('home'), {'viewed_tour': tour.id})
        self.assertIn('last_tour_id', response.cookies)

    def test_cookie_displayed(self):
        tour = Tour.objects.get(name='Пхукет')
        self.client.cookies['last_tour_id'] = tour.id
        response = self.client.get(reverse('home'))
        html = response.content.decode('utf-8')
        self.assertIn('недавно смотрели', html)