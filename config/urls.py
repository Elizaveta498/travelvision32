from django.contrib import admin
from django.urls import path
from core import views as core_views
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', core_views.home, name='home'),
    path('register/', core_views.register_view, name='register'),
    path('login/', core_views.login_view, name='login'),
    path('logout/', core_views.logout_view, name='logout'),
    path('booking/<int:tour_id>/', core_views.booking_create, name='booking_create'),
    path('my-bookings/', core_views.my_bookings, name='my_bookings'),
    path('booking/<int:booking_id>/edit/', core_views.booking_update, name='booking_update'),
    path('booking/<int:booking_id>/delete/', core_views.booking_delete, name='booking_delete'),
]

if settings.DEBUG:
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATICFILES_DIRS[0])