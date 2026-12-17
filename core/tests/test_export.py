from django.test import TestCase, Client
from django.contrib.auth.models import User
from django.urls import reverse
from core.models import Tour, Booking
from openpyxl import load_workbook
import io


class ExportExcelTestCase(TestCase):
    """Тест выгрузки XLSX из админки."""

    def setUp(self):
        self.client = Client()
        self.admin = User.objects.create_superuser(
            username='admin', email='a@a.com', password='admin12345'
        )
        self.tour = Tour.objects.create(
            name='Пхукет', country='Таиланд', price_per_night=85
        )
        self.user = User.objects.create_user(username='ivan', password='pass12345')
        Booking.objects.create(
            user=self.user, tour=self.tour,
            tourists_count=2, nights=3, total_price=510
        )

    def test_export_excel_requires_admin(self):
        """Экспорт недоступен гостю — редирект."""
        response = self.client.get(reverse('admin:export_excel'))
        self.assertNotEqual(response.status_code, 200)

    def test_export_excel_generates_xlsx(self):
        """Админ скачивает Excel-файл с выбранными таблицами."""
        self.client.login(username='admin', password='admin12345')
        response = self.client.post(
            reverse('admin:export_excel'),
            {'tables': ['tour'], 'fields': ['tour__name', 'tour__country']}
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response['Content-Type'],
            'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        )
        wb = load_workbook(io.BytesIO(response.content))
        self.assertIn('Туры', wb.sheetnames)
        ws = wb['Туры']
        # Заголовок первого столбца — ID
        self.assertEqual(ws.cell(row=1, column=1).value, 'ID')
        # ID в файле совпадает с реальным ID тура в БД (может быть не 1)
        self.assertEqual(ws.cell(row=2, column=1).value, self.tour.id)
        # Второй столбец — название тура
        self.assertEqual(ws.cell(row=2, column=2).value, 'Пхукет')