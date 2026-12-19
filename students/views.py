
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import get_user_model, logout
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.views import LoginView
from django.contrib import messages
from django.core.paginator import Paginator
from django.db import transaction
from django.urls import reverse_lazy

from .models import Student
from .forms import StudentForm, StudentCreationForm

User = get_user_model()


# Restrict management pages to staff users
def admin_required(view):
    return user_passes_test(
        lambda user: user.is_authenticated and user.is_staff
    )(view)


# Display the role-selection page
def role_selection(request):

    if request.user.is_authenticated:

        if request.user.is_staff:
            return redirect('home')

        if hasattr(request.user, 'student_profile'):
            return redirect('student_profile')

    return render(request, 'students/role_selection.html')


# Administrator login
class AdminLoginView(LoginView):

    template_name = 'registration/login.html'

    def form_valid(self, form):

        if not form.get_user().is_staff:
            form.add_error(
                None,
                'This account is not authorized for administrator login.'
            )
            return self.form_invalid(form)

        return super().form_valid(form)

    def get_success_url(self):
        return reverse_lazy('home')


# Student login
class StudentLoginView(LoginView):

    template_name = 'registration/login.html'

    def form_valid(self, form):

        user = form.get_user()

        if user.is_staff:
            form.add_error(
                None,
                'Administrators must use the administrator login.'
            )
            return self.form_invalid(form)

        try:
            student = user.student_profile
        except Student.DoesNotExist:
            form.add_error(
                None,
                'No student profile is linked to this account.'
            )
            return self.form_invalid(form)

        if not student.is_active:
            form.add_error(
                None,
                'Your student account is inactive. Contact the administrator.'
            )
            return self.form_invalid(form)

        return super().form_valid(form)

    def get_success_url(self):
        return reverse_lazy('student_profile')


# Admin dashboard
@login_required
@admin_required
def home(request):

    search_query = request.GET.get('search', '')

    students = Student.objects.all()

    if search_query:
        students = students.filter(
            name__icontains=search_query
        ) | students.filter(
            roll_number__icontains=search_query
        ) | students.filter(
            course__icontains=search_query
        )

    paginator = Paginator(students, 5)
    page_obj = paginator.get_page(request.GET.get('page'))

    total_students = Student.objects.count()
    active_students = Student.objects.filter(is_active=True).count()

    total_courses = Student.objects.values(
        'course'
    ).distinct().count()

    return render(request, 'students/home.html', {
        'students': page_obj,
        'page_obj': page_obj,
        'search_query': search_query,
        'total_students': total_students,
        'active_students': active_students,
        'total_courses': total_courses
    })


# Display an individual student's profile to the administrator
@login_required
@admin_required
def student_detail(request, student_id):

    student = get_object_or_404(Student, id=student_id)

    return render(request, 'students/student_detail.html', {
        'student': student
    })


# Display the logged-in student's own profile
@login_required
def student_profile(request):

    try:
        student = request.user.student_profile
    except Student.DoesNotExist:
        messages.error(request, 'No student profile is linked to your account.')
        logout(request)
        return redirect('student_login')

    if not student.is_active:
        messages.error(request, 'Your student account is inactive.')
        logout(request)
        return redirect('student_login')

    return render(request, 'students/student_profile.html', {
        'student': student
    })


# Add a student and create their login account
@login_required
@admin_required
def add_student(request):

    if request.method == 'POST':
        form = StudentCreationForm(request.POST)

        if form.is_valid():
            with transaction.atomic():

                user = User.objects.create_user(
                    username=form.cleaned_data['username'],
                    password=form.cleaned_data['password'],
                    email=form.cleaned_data['email']
                )

                student = form.save(commit=False)
                student.user = user
                student.save()

            messages.success(
                request,
                'Student and login account created successfully!'
            )

            return redirect('home')

    else:
        form = StudentCreationForm()

    return render(request, 'students/add_student.html', {
        'form': form
    })


# Edit an existing student
@login_required
@admin_required
def edit_student(request, student_id):

    student = get_object_or_404(Student, id=student_id)

    if request.method == 'POST':
        form = StudentForm(request.POST, instance=student)

        if form.is_valid():
            form.save()
            messages.success(request, 'Student updated successfully!')
            return redirect('home')

    else:
        form = StudentForm(instance=student)

    return render(request, 'students/edit_student.html', {
        'form': form,
        'student': student
    })


# Delete a student and their linked login account
@login_required
@admin_required
def delete_student(request, student_id):

    if request.method == 'POST':
        student = get_object_or_404(Student, id=student_id)

        with transaction.atomic():
            user = student.user
            student.delete()

            if user:
                user.delete()

        messages.success(request, 'Student deleted successfully!')

    return redirect('home')
