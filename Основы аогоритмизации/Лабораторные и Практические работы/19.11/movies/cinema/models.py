from django.db import models


class Director(models.Model):
    name = models.CharField('Имя режиссёра', max_length=150)
    country = models.CharField('Страна', max_length=100)

    def __str__(self):
        return self.name


class Genre(models.Model):
    name = models.CharField('Название жанра', max_length=100, unique=True)

    def __str__(self):
        return self.name


class Movie(models.Model):
    title = models.CharField('Название', max_length=200)
    year = models.IntegerField('Год')
    rating = models.IntegerField('Рейтинг')
    duration_minutes = models.PositiveIntegerField('Длительность, мин')
    director = models.ForeignKey(Director, on_delete=models.CASCADE, verbose_name='Режиссёр')
    genre = models.ForeignKey(Genre, on_delete=models.PROTECT, verbose_name='Жанр')

    def __str__(self):
        return f'{self.title} ({self.year}) — {self.director}'
