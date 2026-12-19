
from django.contrib import admin
from .models import Student


@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'name',
        'roll_number',
        'email',
        'course',
        'is_active',
        'user'
    )

    list_filter = (
        'is_active',
        'course'
    )

    search_fields = (
        'name',
        'roll_number',
        'email'
    )

    ordering = ('id',)
