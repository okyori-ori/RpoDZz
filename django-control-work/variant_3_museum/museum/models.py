from django.db import models


class Exhibit(models.Model):
    name = models.CharField('Название', max_length=100)
    description = models.TextField('Описание')
    hall = models.CharField('Зал', max_length=100)

    def __str__(self):
        return self.name
