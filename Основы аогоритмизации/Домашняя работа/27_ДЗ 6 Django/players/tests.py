from django.contrib.auth.models import User
from django.test import Client, TestCase


class PlayerTest(TestCase):
    def test_login_greeting_logout_and_csrf(self):
        User.objects.create_user(username="player1", first_name="Алексей", password="TestPassword9")
        self.assertRedirects(self.client.get("/club/"), "/login/?next=/club/")
        self.assertContains(self.client.post("/login/", {"username":"player1", "password":"bad"}), "Неверный логин или пароль")
        self.assertRedirects(self.client.post("/login/", {"username":"player1", "password":"TestPassword9"}), "/club/")
        self.assertContains(self.client.get("/club/"), "Алексей, добро пожаловать в игровой клуб!")
        self.assertEqual(Client().get("/club/").status_code, 302)
        self.assertEqual(self.client.get("/logout/").status_code, 405)
        self.assertRedirects(self.client.post("/logout/"), "/login/")
        self.assertEqual(self.client.get("/club/").status_code, 302)
        self.assertEqual(Client(enforce_csrf_checks=True).post("/logout/").status_code, 403)

    def test_create_player_through_admin(self):
        admin = User.objects.create_superuser("admin", "admin@example.com", "AdminPassword9")
        self.client.force_login(admin)
        response = self.client.post("/admin/auth/user/add/", {
            "username":"player1", "password1":"PlayerPassword9", "password2":"PlayerPassword9",
            "usable_password":"true",
        })
        self.assertEqual(response.status_code, 302)
        player = User.objects.get(username="player1")
        self.assertTrue(player.check_password("PlayerPassword9"))
