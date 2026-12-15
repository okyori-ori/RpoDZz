from django.contrib import admin
from .models import Movie, Director, Genre

admin.site.register([Director, Genre])


@admin.register(Movie)
class MovieAdmin(admin.ModelAdmin):
    list_display = ('title', 'year', 'director', 'genre', 'rating', 'duration_minutes')
    list_filter = ('genre',)
    search_fields = ('title', 'director__name')
    list_select_related = ('director', 'genre')
