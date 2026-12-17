from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, MaxValueValidator

class BaseModel(models.Model):
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата создания")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Дата обновления")

    class Meta:
        abstract = True

class Tour(BaseModel):
    name = models.CharField(max_length=200, verbose_name="Название тура")
    country = models.CharField(max_length=100, verbose_name="Страна")
    price_per_night = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Цена за ночь (USD)")
    description = models.TextField(blank=True, verbose_name="Описание")
    is_active = models.BooleanField(default=True, verbose_name="Активен")

    def __str__(self):
        return f"{self.name} ({self.country})"

class Booking(BaseModel):
    STATUS_CHOICES = [
        ('pending', 'Ожидает подтверждения'),
        ('confirmed', 'Подтверждено'),
        ('cancelled', 'Отменено'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='bookings', verbose_name="Пользователь")
    tour = models.ForeignKey(Tour, on_delete=models.CASCADE, related_name='bookings', verbose_name="Тур")
    
    # НОВОЕ ПОЛЕ: Дата заезда
    check_in = models.DateField(null=True, blank=True, verbose_name="Дата заезда")
    
    tourists_count = models.PositiveIntegerField(default=1, validators=[MinValueValidator(1), MaxValueValidator(10)], verbose_name="Количество туристов")
    nights = models.PositiveIntegerField(default=1, verbose_name="Количество ночей")
    total_price = models.DecimalField(max_digits=12, decimal_places=2, verbose_name="Итоговая стоимость")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending', verbose_name="Статус")

    def __str__(self):
        return f"Бронь #{self.id} — {self.user.username} — {self.tour.name}"

class Review(BaseModel):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='reviews', verbose_name="Пользователь")
    tour = models.ForeignKey(Tour, on_delete=models.CASCADE, related_name='reviews', verbose_name="Тур")
    rating = models.PositiveIntegerField(validators=[MinValueValidator(1), MaxValueValidator(5)], verbose_name="Оценка (1-5)")
    text = models.TextField(verbose_name="Текст отзыва")

    def __str__(self):
        return f"Отзыв от {self.user.username} на {self.tour.name}"