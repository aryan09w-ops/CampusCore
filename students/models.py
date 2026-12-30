from django.conf import settings
from django.db import models
from django.db.models import Q
from django.db.models.functions import Lower
from django.urls import reverse


class Course(models.Model):
    name = models.CharField(max_length=100)

    class Meta:
        ordering = ['name']
        constraints = [
            models.UniqueConstraint(
                Lower('name'),
                name='course_name_ci_unique',
                violation_error_message='A course with this name already exists.',
            ),
        ]

    def __str__(self):
        return self.name


class StudentQuerySet(models.QuerySet):
    def active(self):
        return self.filter(is_active=True)

    def search(self, term):
        return self.filter(
            Q(name__icontains=term)
            | Q(roll_number__icontains=term)
            | Q(email__icontains=term)
            | Q(course__name__icontains=term)
        )


class Student(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='student_profile',
    )
    name = models.CharField(max_length=100)
    roll_number = models.CharField(max_length=20, unique=True)
    email = models.EmailField()
    # PROTECT: a course cannot be removed while students are enrolled in it.
    course = models.ForeignKey(
        Course,
        on_delete=models.PROTECT,
        related_name='students',
    )
    is_active = models.BooleanField('active', default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    objects = StudentQuerySet.as_manager()

    class Meta:
        ordering = ['name', 'pk']
        constraints = [
            models.UniqueConstraint(
                Lower('email'),
                name='student_email_ci_unique',
                violation_error_message='A student with this email already exists.',
            ),
        ]

    def __str__(self):
        return f'{self.name} ({self.roll_number})'

    def get_absolute_url(self):
        return reverse('students:student_detail', args=[self.pk])
