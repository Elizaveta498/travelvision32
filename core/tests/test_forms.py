from django.test import TestCase
from django.contrib.auth.models import User
from django.contrib.auth.forms import AuthenticationForm
from core.forms import RegisterForm


class FormTestCase(TestCase):
    """Тесты форм: регистрация и логин."""

    def setUp(self):
        self.user = User.objects.create_user(username='existing', password='StrongPass_2026!')

    def test_valid_register_form(self):
        """Форма с корректными данными должна быть валидной."""
        form = RegisterForm(data={
            'username': 'newuser',
            'email': 'new@test.com',
            'password1': 'Str0ng_P@ssw0rd_2026!',
            'password2': 'Str0ng_P@ssw0rd_2026!',
        })
        self.assertTrue(form.is_valid(), form.errors)

    def test_invalid_register_form_passwords_mismatch(self):
        """Пароли не совпадают — форма невалидна."""
        form = RegisterForm(data={
            'username': 'newuser',
            'email': 'new@test.com',
            'password1': 'Str0ng_P@ssw0rd_2026!',
            'password2': 'Different123',
        })
        self.assertFalse(form.is_valid())
        self.assertIn('password2', form.errors)

    def test_invalid_register_form_no_email(self):
        """Без email форма невалидна."""
        form = RegisterForm(data={
            'username': 'newuser',
            'email': '',
            'password1': 'Str0ng_P@ssw0rd_2026!',
            'password2': 'Str0ng_P@ssw0rd_2026!',
        })
        self.assertFalse(form.is_valid())
        self.assertIn('email', form.errors)

    def test_login_form_valid(self):
        """Форма логина с корректными данными валидна."""
        form = AuthenticationForm(data={
            'username': 'existing',
            'password': 'StrongPass_2026!',
        })
        self.assertTrue(form.is_valid())

    def test_login_form_invalid_password(self):
        """Форма логина с неверным паролем невалидна."""
        form = AuthenticationForm(data={
            'username': 'existing',
            'password': 'WrongPassword',
        })
        self.assertFalse(form.is_valid())