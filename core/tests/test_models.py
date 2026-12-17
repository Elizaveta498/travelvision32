import time
from django.test import TestCase
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from core.models import Tour, Booking, Review


class ModelTestCase(TestCase):
    """Тесты моделей: создание, связи, даты, валидация."""

    def setUp(self):
        self.user = User.objects.create_user(username='testuser', password='testpass123')
        self.tour = Tour.objects.create(
            name='Тестовый тур',
            country='Тестландия',
            price_per_night=100.00,
            description='Описание'
        )

    def test_tour_creation(self):
        self.assertEqual(Tour.objects.count(), 1)
        self.assertEqual(self.tour.name, 'Тестовый тур')

    def test_booking_creation(self):
        booking = Booking.objects.create(
            user=self.user, tour=self.tour,
            tourists_count=2, nights=5, total_price=1000.00
        )
        self.assertEqual(booking.user, self.user)
        self.assertEqual(booking.tour, self.tour)
        self.assertEqual(Booking.objects.count(), 1)

    def test_review_creation(self):
        review = Review.objects.create(
            user=self.user, tour=self.tour, rating=5, text='Отличный тур!'
        )
        self.assertEqual(review.rating, 5)
        self.assertEqual(review.tour, self.tour)

    def test_created_updated_fields(self):
        """Проверяем, что created_at и updated_at заполняются автоматически."""
        self.assertIsNotNone(self.tour.created_at)
        self.assertIsNotNone(self.tour.updated_at)
        old_updated = self.tour.updated_at
        time.sleep(0.01)
        self.tour.name = 'Новое имя'
        self.tour.save()
        self.tour.refresh_from_db()
        self.assertNotEqual(self.tour.updated_at, old_updated)

    def test_cascade_delete(self):
        Booking.objects.create(
            user=self.user, tour=self.tour,
            tourists_count=1, nights=1, total_price=100.00
        )
        self.user.delete()
        self.assertEqual(Booking.objects.count(), 0)

    def test_booking_validators(self):
        """Валидация: количество туристов не должно превышать 10."""
        booking = Booking(
            user=self.user, tour=self.tour,
            tourists_count=15, nights=1, total_price=100.00
        )
        with self.assertRaises(ValidationError):
            booking.full_clean()