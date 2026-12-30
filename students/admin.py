from django.contrib import admin

from . import services
from .models import Course, Student


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    search_fields = ('name',)


@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ('name', 'roll_number', 'email', 'course', 'is_active', 'user')
    list_filter = ('is_active', 'course')
    list_select_related = ('course', 'user')
    search_fields = ('name', 'roll_number', 'email')
    autocomplete_fields = ('course', 'user')
    readonly_fields = ('created_at', 'updated_at')

    def save_model(self, request, obj, form, change):
        super().save_model(request, obj, form, change)
        services.sync_account_email(obj)

    def delete_model(self, request, obj):
        services.delete_student(obj)

    def delete_queryset(self, request, queryset):
        for student in queryset.select_related('user'):
            services.delete_student(student)
