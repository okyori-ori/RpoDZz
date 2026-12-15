from django.test import TestCase
from django.db.models.deletion import ProtectedError
from .models import Movie, Genre, Director


class CinemaTests(TestCase):
    def test_catalogue(self):
        self.client.post('/genre/add/', {'name':'Драма'})
        self.client.post('/genre/add/', {'name':'Драма'})
        self.assertEqual(Genre.objects.count(), 1)
        self.client.post('/director/add/', {'name':'Анна', 'country':'Россия'})
        for year in [2000,2020]:
            self.client.post('/movie/add/', dict(title='Кадр', year=year, rating=8,
                             duration_minutes=100, director=1, genre=1))
        self.assertEqual(Movie.objects.count(), 2)
        self.assertEqual(self.client.get('/?sort=-year').context['films'][0].year,2020)
        self.assertFalse(self.client.get('/?genre=2').context['films'].exists())
        with self.assertRaises(ProtectedError):
            Genre.objects.get().delete()
        Director.objects.get().delete()
        self.assertFalse(Movie.objects.exists())
