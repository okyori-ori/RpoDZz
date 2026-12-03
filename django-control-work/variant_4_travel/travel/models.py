from django.db import models


class Tour(models.Model):
    name = models.CharField('Название', max_length=100)
    country = models.CharField('Страна', max_length=100)
    price = models.DecimalField('Цена', max_digits=10, decimal_places=2)
    is_hot = models.BooleanField('Горящий тур', default=False)

    def __str__(self):
        return self.name
