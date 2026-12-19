
from django.contrib import admin
from django.urls import path
from django.contrib.auth import views as auth_views

from students.views import (
    role_selection,
    AdminLoginView,
    StudentLoginView,
    home,
    student_detail,
    student_profile,
    add_student,
    edit_student,
    delete_student
)


urlpatterns = [
    path('admin/', admin.site.urls),

    path('', role_selection, name='role_selection'),

    path(
        'admin-login/',
        AdminLoginView.as_view(),
        name='admin_login'
    ),

    path(
        'student-login/',
        StudentLoginView.as_view(),
        name='student_login'
    ),

    path(
        'logout/',
        auth_views.LogoutView.as_view(),
        name='logout'
    ),

    path('dashboard/', home, name='home'),

    path(
        'student-profile/',
        student_profile,
        name='student_profile'
    ),

    path(
        'change-password/',
        auth_views.PasswordChangeView.as_view(
            template_name='registration/password_change_form.html',
            success_url='/password-change-done/'
        ),
        name='password_change'
    ),

    path(
        'password-change-done/',
        auth_views.PasswordChangeDoneView.as_view(
            template_name='registration/password_change_done.html'
        ),
        name='password_change_done'
    ),

    path(
        'student/<int:student_id>/',
        student_detail,
        name='student_detail'
    ),

    path('add-student/', add_student, name='add_student'),

    path(
        'edit-student/<int:student_id>/',
        edit_student,
        name='edit_student'
    ),

    path(
        'delete-student/<int:student_id>/',
        delete_student,
        name='delete_student'
    ),
]
