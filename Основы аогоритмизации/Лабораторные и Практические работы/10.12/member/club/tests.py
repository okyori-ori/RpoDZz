from django.test import TestCase
from django.contrib.auth.models import User
from .models import Event, Enrollment


class ClubTests(TestCase):
    def test_access(self):
        self.assertRedirects(self.client.get('/profile/'), '/login/?next=/profile/')
        self.assertContains(self.client.post('/login/', {'username':'n','password':'x'}),'errorlist')
        for name in ['anna','ivan']:
            user = User.objects.create_user(name, password='TestPassword-250')
            event = Event.objects.create(title='Встреча '+name, date='2027-01-21')
            Enrollment.objects.create(user=user,event=event)
        for name,other in [('anna','ivan'),('ivan','anna')]:
            self.assertRedirects(self.client.post('/login/', dict(username=name,password='TestPassword-250')), '/profile/')
            response = self.client.get('/profile/')
            self.assertContains(response,'Встреча '+name)
            self.assertNotContains(response,'Встреча '+other)
            self.assertEqual(self.client.get('/admin/').status_code,302)
            self.assertEqual(self.client.get('/logout/').status_code,405)
            self.assertRedirects(self.client.post('/logout/'),'/login/')
            self.assertEqual(self.client.get('/profile/').status_code,302)

    def test_signup(self):
        self.assertRedirects(self.client.post('/signup/', dict(username='newuser',
            password1='TestPassword-250',password2='TestPassword-250')), '/login/')
        self.client.force_login(User.objects.get(username='newuser'))
        self.assertContains(self.client.get('/profile/'),'Вы пока не записаны на мероприятия')
