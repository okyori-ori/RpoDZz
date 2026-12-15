from django.conf import settings
from django.db import models


class Event(models.Model):
    title = models.CharField('Название', max_length=150)
    date = models.DateField('Дата')

    def __str__(self):
        return f'{self.title} ({self.date:%d.%m.%Y})'


class Enrollment(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, verbose_name='Участник')
    event = models.ForeignKey(Event, on_delete=models.CASCADE, verbose_name='Мероприятие')

    class Meta:
        constraints = [models.UniqueConstraint(fields=['user','event'], name='one_enrollment')]

    def __str__(self):
        return f'{self.user} — {self.event}'
