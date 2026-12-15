from django.shortcuts import render, redirect
from .models import Movie, Genre
from .forms import DirectorForm, GenreForm, MovieForm

FORMS = {'movie': (MovieForm, 'Новый фильм'), 'genre': (GenreForm, 'Новый жанр'),
         'director': (DirectorForm, 'Новый режиссёр')}


def movie_list(request):
    films = Movie.objects.select_related('director', 'genre')
    genre = request.GET.get('genre', '')
    query = request.GET.get('q', '').strip()
    if genre.isdecimal() and len(genre) < 19:
        films = films.filter(genre_id=int(genre))
    if query:
        films = films.filter(title__icontains=query)
    order = request.GET.get('sort', 'title')
    if order not in ('title', '-year', 'year', '-rating', 'duration_minutes'):
        order = 'title'
    return render(request, 'movie_list.html', {
        'films': films.order_by(order, 'title'), 'genres': Genre.objects.order_by('name'),
        'selected': genre, 'query': query, 'sort': order})


def add(request, kind):
    form_class, title = FORMS[kind]
    form = form_class(request.POST if request.method == 'POST' else None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        return redirect('movie_list')
    return render(request, 'form.html', {'form': form, 'title': title})
