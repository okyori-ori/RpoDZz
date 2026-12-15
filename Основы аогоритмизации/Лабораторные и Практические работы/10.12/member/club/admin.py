from django.contrib import admin
from .models import Event, Enrollment


@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = ('title', 'date')


@admin.register(Enrollment)
class EnrollmentAdmin(admin.ModelAdmin):
    list_display = ('user', 'event')
    list_select_related = ('user', 'event')
