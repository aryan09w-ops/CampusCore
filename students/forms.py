from django import forms
from django.contrib.auth import get_user_model, password_validation
from django.contrib.auth.forms import AuthenticationForm
from django.core.exceptions import ValidationError
from django.db import transaction

from . import services
from .models import Course, Student

User = get_user_model()


class AdminAuthenticationForm(AuthenticationForm):
    """Login form that only accepts staff accounts."""

    def confirm_login_allowed(self, user):
        super().confirm_login_allowed(user)
        if not user.is_staff:
            raise ValidationError(
                'This account is not authorized for administrator login.',
                code='not_staff',
            )


class StudentAuthenticationForm(AuthenticationForm):
    """Login form that only accepts accounts with an active student record."""

    def confirm_login_allowed(self, user):
        super().confirm_login_allowed(user)
        if user.is_staff:
            raise ValidationError(
                'Administrators must use the administrator login.',
                code='is_staff',
            )

        student = getattr(user, 'student_profile', None)
        if student is None:
            raise ValidationError(
                'No student profile is linked to this account.',
                code='no_profile',
            )
        if not student.is_active:
            raise ValidationError(
                'Your student account is inactive. Contact the administrator.',
                code='inactive_student',
            )


class CourseForm(forms.ModelForm):
    class Meta:
        model = Course
        fields = ['name']


class StudentForm(forms.ModelForm):
    class Meta:
        model = Student
        fields = ['name', 'roll_number', 'email', 'course', 'is_active']
        help_texts = {
            'is_active': 'Inactive students cannot sign in.',
        }

    @transaction.atomic
    def save(self, commit=True):
        student = super().save(commit)
        if commit:
            services.sync_account_email(student)
        return student


class StudentCreationForm(forms.ModelForm):
    """Create a student record together with its login account."""

    username = forms.CharField(
        max_length=150,
        validators=User._meta.get_field('username').validators,
        widget=forms.TextInput(attrs={'autocomplete': 'off'}),
    )
    password = forms.CharField(
        label='Temporary password',
        strip=False,
        widget=forms.PasswordInput(attrs={'autocomplete': 'new-password'}),
        help_text=password_validation.password_validators_help_text_html,
    )

    class Meta(StudentForm.Meta):
        pass

    def clean_username(self):
        username = User.normalize_username(self.cleaned_data['username'])
        if User.objects.filter(username__iexact=username).exists():
            raise ValidationError('This username is already taken.')
        return username

    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get('password')
        if password:
            # Unsaved user, so the similarity check can see their details.
            user = User(
                username=cleaned_data.get('username', ''),
                email=cleaned_data.get('email', ''),
            )
            try:
                password_validation.validate_password(password, user)
            except ValidationError as error:
                self.add_error('password', error)
        return cleaned_data

    def save(self, commit=True):
        if not commit:
            raise ValueError('StudentCreationForm always saves the login account.')
        student = super().save(commit=False)
        services.create_account(
            student,
            username=self.cleaned_data['username'],
            password=self.cleaned_data['password'],
        )
        return student


class StudentFilterForm(forms.Form):
    """Search box and filters above the student directory."""

    STATUS_CHOICES = [
        ('', 'Any status'),
        ('active', 'Active'),
        ('inactive', 'Inactive'),
    ]

    q = forms.CharField(
        label='Search',
        required=False,
        widget=forms.SearchInput(
            attrs={'placeholder': 'Name, roll number, email or course'}
        ),
    )
    course = forms.ModelChoiceField(
        Course.objects.all(), required=False, empty_label='All courses'
    )
    status = forms.ChoiceField(choices=STATUS_CHOICES, required=False)

    def filter(self, queryset):
        """Apply every valid filter; values that fail validation are ignored."""
        self.is_valid()
        data = self.cleaned_data
        if data.get('q'):
            queryset = queryset.search(data['q'])
        if data.get('course'):
            queryset = queryset.filter(course=data['course'])
        if data.get('status'):
            queryset = queryset.filter(is_active=data['status'] == 'active')
        return queryset
