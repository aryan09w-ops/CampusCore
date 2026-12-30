from django.contrib.auth.views import LogoutView
from django.urls import path

from . import views

app_name = 'students'

urlpatterns = [
    # Authentication
    path('', views.RoleSelectionView.as_view(), name='role_selection'),
    path('login/admin/', views.AdminLoginView.as_view(), name='admin_login'),
    path('login/student/', views.StudentLoginView.as_view(), name='student_login'),
    path('logout/', LogoutView.as_view(), name='logout'),
    path('password/', views.PasswordChangeView.as_view(), name='password_change'),

    # Student portal
    path('profile/', views.StudentProfileView.as_view(), name='student_profile'),

    # Administration
    path('dashboard/', views.DashboardView.as_view(), name='dashboard'),
    path('students/', views.StudentListView.as_view(), name='student_list'),
    path('students/add/', views.StudentCreateView.as_view(), name='student_add'),
    path('students/<int:pk>/', views.StudentDetailView.as_view(), name='student_detail'),
    path('students/<int:pk>/edit/', views.StudentUpdateView.as_view(), name='student_edit'),
    path('students/<int:pk>/delete/', views.StudentDeleteView.as_view(), name='student_delete'),
    path('courses/', views.CourseListView.as_view(), name='course_list'),
    path('courses/add/', views.CourseCreateView.as_view(), name='course_add'),
    path('courses/<int:pk>/edit/', views.CourseUpdateView.as_view(), name='course_edit'),
    path('courses/<int:pk>/delete/', views.CourseDeleteView.as_view(), name='course_delete'),
]
