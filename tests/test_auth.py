from django.test import TestCase
from django.urls import reverse

from apps.accounts.models import User


class AuthenticationTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="authuser", password="StrongPass123!", role=User.Role.RECRUITER)

    def test_login_page_loads(self):
        response = self.client.get(reverse("accounts:login"))
        self.assertEqual(response.status_code, 200)

    def test_protected_page_redirects_when_not_logged_in(self):
        response = self.client.get(reverse("candidates:list"))
        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse("accounts:login"), response.url)

    def test_login_success(self):
        ok = self.client.login(username="authuser", password="StrongPass123!")
        self.assertTrue(ok)
        response = self.client.get(reverse("core:home"), follow=True)
        self.assertEqual(response.status_code, 200)

    def test_login_failure_wrong_password(self):
        ok = self.client.login(username="authuser", password="WrongPassword")
        self.assertFalse(ok)

    def test_logout(self):
        self.client.login(username="authuser", password="StrongPass123!")
        response = self.client.post(reverse("accounts:logout"), follow=True)
        self.assertEqual(response.status_code, 200)
        response = self.client.get(reverse("candidates:list"))
        self.assertEqual(response.status_code, 302)

    def test_password_reset_page_loads(self):
        response = self.client.get(reverse("accounts:password_reset"))
        self.assertEqual(response.status_code, 200)
