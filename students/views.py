from django.contrib import messages
from django.contrib.auth import views as auth_views
from django.contrib.messages.views import SuccessMessageMixin
from django.db.models import Count, ProtectedError, Q
from django.shortcuts import redirect
from django.urls import reverse_lazy
from django.views.generic import (
    CreateView,
    DeleteView,
    DetailView,
    ListView,
    TemplateView,
    UpdateView,
)

from . import services
from .forms import (
    AdminAuthenticationForm,
    CourseForm,
    StudentAuthenticationForm,
    StudentCreationForm,
    StudentFilterForm,
    StudentForm,
)
from .mixins import ActiveAccountMixin, StaffRequiredMixin
from .models import Course, Student


# --- Authentication -------------------------------------------------------


class RoleSelectionView(TemplateView):
    """Public landing page; forwards signed-in users to their home page."""

    template_name = 'students/role_selection.html'

    def dispatch(self, request, *args, **kwargs):
        user = request.user
        if user.is_authenticated:
            if user.is_staff:
                return redirect('students:dashboard')
            if hasattr(user, 'student_profile'):
                return redirect('students:student_profile')
        return super().dispatch(request, *args, **kwargs)


class AdminLoginView(auth_views.LoginView):
    template_name = 'students/login.html'
    authentication_form = AdminAuthenticationForm
    redirect_authenticated_user = True
    extra_context = {'role': 'Administrator'}


class StudentLoginView(auth_views.LoginView):
    template_name = 'students/login.html'
    authentication_form = StudentAuthenticationForm
    redirect_authenticated_user = True
    extra_context = {'role': 'Student'}


class PasswordChangeView(
    ActiveAccountMixin, SuccessMessageMixin, auth_views.PasswordChangeView
):
    # Not "registration/password_change_form.html": django.contrib.admin ships
    # a template with that name, and it would be found first.
    template_name = 'students/password_change.html'
    success_url = reverse_lazy('students:role_selection')
    success_message = 'Your password has been changed.'


# --- Student portal -------------------------------------------------------


class StudentProfileView(ActiveAccountMixin, TemplateView):
    """The signed-in student's own record."""

    template_name = 'students/student_profile.html'

    def dispatch(self, request, *args, **kwargs):
        if request.user.is_staff:
            return redirect('students:dashboard')
        return super().dispatch(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        return super().get_context_data(
            student=self.request.user.student_profile, **kwargs
        )


# --- Administration -------------------------------------------------------


class DashboardView(StaffRequiredMixin, TemplateView):
    template_name = 'students/dashboard.html'

    def get_context_data(self, **kwargs):
        stats = Student.objects.aggregate(
            total=Count('pk'),
            active=Count('pk', filter=Q(is_active=True)),
        )
        stats['inactive'] = stats['total'] - stats['active']
        courses = Course.objects.annotate(
            student_count=Count('students')
        ).order_by('-student_count', 'name')
        return super().get_context_data(
            stats=stats,
            courses=courses,
            recent_students=Student.objects.select_related('course').order_by(
                '-created_at', '-pk'
            )[:5],
            **kwargs,
        )


class StudentListView(StaffRequiredMixin, ListView):
    template_name = 'students/student_list.html'
    context_object_name = 'students'
    paginate_by = 10

    def get_queryset(self):
        self.filter_form = StudentFilterForm(self.request.GET)
        return self.filter_form.filter(Student.objects.select_related('course'))

    def get_context_data(self, **kwargs):
        return super().get_context_data(
            filter_form=self.filter_form,
            is_filtered=any(self.filter_form.cleaned_data.values()),
            **kwargs,
        )


class StudentDetailView(StaffRequiredMixin, DetailView):
    queryset = Student.objects.select_related('course', 'user')


class StudentCreateView(StaffRequiredMixin, SuccessMessageMixin, CreateView):
    model = Student
    form_class = StudentCreationForm
    success_message = '%(name)s was added and can now sign in as “%(username)s”.'


class StudentUpdateView(StaffRequiredMixin, SuccessMessageMixin, UpdateView):
    model = Student
    form_class = StudentForm
    success_message = '%(name)s was updated.'


class StudentDeleteView(StaffRequiredMixin, DeleteView):
    model = Student
    template_name = 'students/confirm_delete.html'
    success_url = reverse_lazy('students:student_list')
    extra_context = {
        'warning': 'This permanently deletes the student record and its login account.',
    }

    def form_valid(self, form):
        name = self.object.name
        services.delete_student(self.object)
        messages.success(self.request, f'{name} was deleted.')
        return redirect(self.success_url)


class CourseListView(StaffRequiredMixin, ListView):
    queryset = Course.objects.annotate(student_count=Count('students')).order_by('name')
    context_object_name = 'courses'


class CourseCreateView(StaffRequiredMixin, SuccessMessageMixin, CreateView):
    model = Course
    form_class = CourseForm
    success_url = reverse_lazy('students:course_list')
    success_message = '%(name)s was added.'


class CourseUpdateView(StaffRequiredMixin, SuccessMessageMixin, UpdateView):
    model = Course
    form_class = CourseForm
    success_url = reverse_lazy('students:course_list')
    success_message = '%(name)s was updated.'


class CourseDeleteView(StaffRequiredMixin, DeleteView):
    model = Course
    template_name = 'students/confirm_delete.html'
    success_url = reverse_lazy('students:course_list')
    extra_context = {'warning': 'Courses with enrolled students cannot be deleted.'}

    def form_valid(self, form):
        name = self.object.name
        try:
            self.object.delete()
        except ProtectedError:
            messages.error(
                self.request,
                f'{name} still has enrolled students, so it was not deleted.',
            )
        else:
            messages.success(self.request, f'{name} was deleted.')
        return redirect(self.success_url)
