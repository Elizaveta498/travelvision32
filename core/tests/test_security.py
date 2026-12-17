from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth.models import User


class SecurityTestCase(TestCase):
    """Проверка хеширования паролей и обработки XSS/инъекций."""

    def test_password_hashed(self):
        """Пароль в БД хранится в виде хеша, не в открытом виде."""
        user = User.objects.create_user(username='sec', password='Qwerty123')
        self.assertNotEqual(user.password, 'Qwerty123')
        self.assertTrue(user.password.startswith('pbkdf2_sha256$'))

    def test_xss_escaping(self):
        """Опасный скрипт в поиске не исполняется, а экранируется."""
        client = Client()
        response = client.get(reverse('home'), {'search': '<script>alert(1)</script>'})
        self.assertEqual(response.status_code, 200)
        # В ответе не должно быть сырого тега <script>
        self.assertNotContains(response, '<script>alert(1)</script>')
        # Должен быть экранированный вариант
        self.assertContains(response, '&lt;script&gt;')

    def test_sql_injection_in_search(self):
        """SQL-инъекция в поиске не ломает приложение."""
        client = Client()
        response = client.get(reverse('home'), {'search': "' OR 1=1 --"})
        self.assertEqual(response.status_code, 200)
        # Все туры не должны вывалиться из-за инъекции, только совпадения