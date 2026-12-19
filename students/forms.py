
from django import forms
from django.contrib.auth import get_user_model
from .models import Student

User = get_user_model()


class StudentForm(forms.ModelForm):

    class Meta:
        model = Student
        fields = ['name', 'roll_number', 'email', 'course', 'is_active']


class StudentCreationForm(forms.ModelForm):

    username = forms.CharField(max_length=150)

    password = forms.CharField(
        min_length=8,
        widget=forms.PasswordInput,
        help_text='Password must contain at least 8 characters.'
    )

    class Meta:
        model = Student
        fields = ['name', 'roll_number', 'email', 'course', 'is_active']

    def clean_username(self):
        username = self.cleaned_data['username']

        if User.objects.filter(username=username).exists():
            raise forms.ValidationError(
                'This username is already taken.'
            )

        return username
