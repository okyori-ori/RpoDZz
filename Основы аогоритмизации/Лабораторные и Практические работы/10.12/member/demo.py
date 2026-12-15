"""Заполнение учебного проекта через формы административной панели."""
import os
import django
from getpass import getpass

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()
from django.contrib.auth.models import User
from django.test import Client
from club.models import Event, Enrollment


def create_demo(password):
    admin = User.objects.filter(is_superuser=True, is_active=True).first()
    if not admin:
        raise SystemExit('Сначала выполните python manage.py createsuperuser')
    client = Client()
    client.force_login(admin)
    try:
        for index, (login, title) in enumerate([('anna', 'Книжный клуб'), ('ivan', 'Шахматный турнир')], 1):
            if User.objects.filter(username=login).exists():
                print('Уже существует', login)
                continue
            def submit(path, data):
                response = client.post('/admin/' + path + '/add/', {**data, '_save':'1'})
                if response.status_code != 302:
                    raise ValueError(response.context_data['adminform'].form.errors.as_text())
            submit('auth/user', dict(username=login, password1=password, password2=password, usable_password='true'))
            user = User.objects.get(username=login)
            submit('club/event', dict(title=title, date=f'2027-02-0{index}'))
            event = Event.objects.filter(title=title).latest('pk')
            submit('club/enrollment', dict(user=user.pk, event=event.pk))
            print(login, event)
    finally:
        client.logout()


if __name__ == '__main__':
    create_demo(getpass('Задайте временный пароль двух учебных участников: '))
