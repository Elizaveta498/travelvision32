from django.contrib import admin
from django.http import HttpResponse
from django.urls import path
from django.template.response import TemplateResponse
from .models import Tour, Booking, Review
import openpyxl
from openpyxl import Workbook

# Регистрируем модели в админке
@admin.register(Tour)
class TourAdmin(admin.ModelAdmin):
    list_display = ('name', 'country', 'price_per_night', 'is_active')

@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'tour', 'total_price', 'status')

@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ('user', 'tour', 'rating')


# ---------------------------------------------------------
# КАСТОМНАЯ СТРАНИЦА ДЛЯ ВЫГРУЗКИ XLSX
# ---------------------------------------------------------
def export_excel_view(request):
    """
    Функция-представление для страницы выгрузки отчета.
    Она получает данные из формы (какие поля выбрал админ) и генерирует Excel-файл.
    """
    # Если админ нажал кнопку "Скачать" (метод POST)
    if request.method == 'POST':
        # Получаем выбранные таблицы и поля
        selected_tables = request.POST.getlist('tables')
        
        # Создаем новую книгу Excel
        wb = Workbook()
        # Удаляем лист по умолчанию
        default_ws = wb.active
        
        # Флаг, чтобы понять, добавили ли мы хотя бы один лист
        has_data = False

        # Если админ выбрал таблицу "Туры" (Tour)
        if 'tour' in selected_tables:
            ws = wb.create_sheet("Туры")
            # Заголовки для таблицы Туров
            ws.append(['ID', 'Название', 'Страна', 'Цена за ночь', 'Активен', 'Дата создания'])
            
            # Получаем все туры из базы данных
            for tour in Tour.objects.all():
                ws.append([
                    tour.id, 
                    tour.name, 
                    tour.country, 
                    float(tour.price_per_night), 
                    tour.is_active, 
                    tour.created_at.strftime("%d.%m.%Y %H:%M") if tour.created_at else ''
                ])
            has_data = True

        # Если админ выбрал таблицу "Бронирования" (Booking)
        if 'booking' in selected_tables:
            ws = wb.create_sheet("Бронирования")
            ws.append(['ID', 'Пользователь', 'Тур', 'Туристы', 'Ночей', 'Сумма ($)', 'Статус', 'Дата'])
            
            for booking in Booking.objects.all():
                ws.append([
                    booking.id,
                    booking.user.username,
                    booking.tour.name,
                    booking.tourists_count,
                    booking.nights,
                    float(booking.total_price),
                    booking.get_status_display(),
                    booking.created_at.strftime("%d.%m.%Y %H:%M") if booking.created_at else ''
                ])
            has_data = True

        # Если админ выбрал таблицу "Отзывы" (Review)
        if 'review' in selected_tables:
            ws = wb.create_sheet("Отзывы")
            ws.append(['ID', 'Пользователь', 'Тур', 'Оценка', 'Текст', 'Дата'])
            
            for review in Review.objects.all():
                ws.append([
                    review.id,
                    review.user.username,
                    review.tour.name,
                    review.rating,
                    review.text,
                    review.created_at.strftime("%d.%m.%Y %H:%M") if review.created_at else ''
                ])
            has_data = True

        # Если не выбрано ни одной таблицы — возвращаем ошибку
        if not has_data:
            return HttpResponse("Вы не выбрали ни одной таблицы для выгрузки.", status=400)

        # Удаляем пустой лист, который создался по умолчанию
        wb.remove(default_ws)

        # Настраиваем заголовки ответа для скачивания файла
        response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
        response['Content-Disposition'] = 'attachment; filename="travelvision_report.xlsx"'
        
        # Сохраняем книгу Excel прямо в ответ
        wb.save(response)
        return response

    # Если метод GET (просто открыли страницу) — показываем форму
    context = dict(
        admin.site.each_context(request), # Стандартный контекст админки
        title="Выгрузка данных в Excel",
        tables=[
            {'id': 'tour', 'name': 'Туры (Tour)'},
            {'id': 'booking', 'name': 'Бронирования (Booking)'},
            {'id': 'review', 'name': 'Отзывы (Review)'},
        ]
    )
    return TemplateResponse(request, "admin/export_excel.html", context)


# Переопределяем стандартную админку, чтобы добавить туда нашу кнопку и страницу
class CustomAdminSite(admin.AdminSite):
    site_header = "TravelVision Администрирование"

    def get_urls(self):
        urls = super().get_urls()
        # Добавляем свой URL для страницы выгрузки
        custom_urls = [
            path('export-excel/', self.admin_view(export_excel_view), name='export_excel'),
        ]
        return custom_urls + urls

# Переопределяем стандартную админку (это нужно, чтобы кнопка появилась)
admin.site.__class__ = CustomAdminSite
admin.site.index_template = 'admin/export_index.html'