from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth.models import User
from core.models import Tour


class AuthTestCase(TestCase):
    """Проверка разграничения прав (гость / пользователь / админ)."""

    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(username='user1', password='pass12345')
        self.admin = User.objects.create_superuser(
            username='admin1', email='a@a.com', password='admin12345'
        )
        self.tour = Tour.objects.create(
            name='Рим', country='Италия', price_per_night=140.00
        )

    def test_guest_cannot_access_booking(self):
        """Гость не может открыть страницу бронирования — редирект на логин."""
        response = self.client.get(reverse('booking_create', args=[self.tour.id]))
        self.assertEqual(response.status_code, 302)
        self.assertIn('/login/', response.url)

    def test_user_can_access_booking(self):
        """Авторизованный пользователь получает доступ к бронированию."""
        self.client.login(username='user1', password='pass12345')
        response = self.client.get(reverse('booking_create', args=[self.tour.id]))
        self.assertEqual(response.status_code, 200)

    def test_user_cannot_access_admin(self):
        """Обычный пользователь не может войти в админку."""
        login_ok = self.client.login(username='user1', password='pass12345')
        response = self.client.get('/admin/')
        # Не суперпользователя редиректит на страницу логина админки
        self.assertEqual(response.status_code, 302)

    def test_admin_can_access_admin(self):
        """Администратор имеет доступ в админку."""
        self.client.login(username='admin1', password='admin12345')
        response = self.client.get('/admin/')
        self.assertEqual(response.status_code, 200)

    def test_my_bookings_requires_login(self):
        """Страница моих броней закрыта для гостей."""
        response = self.client.get(reverse('my_bookings'))
        self.assertEqual(response.status_code, 302)