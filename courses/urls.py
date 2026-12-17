from django.contrib.auth import views as auth_views
from django.urls import path

from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('courses/', views.course_list, name='course_list'),
    path('courses/create/', views.CourseCreateView.as_view(), name='course_create'),
    path('courses/<int:pk>/', views.CourseDetailView.as_view(), name='course_detail'),
    path('courses/<int:pk>/edit/', views.CourseUpdateView.as_view(), name='course_edit'),
    path('courses/<int:pk>/delete/', views.CourseDeleteView.as_view(), name='course_delete'),
    path('courses/<int:pk>/lessons/add/', views.lesson_create, name='lesson_create'),
    path('courses/<int:pk>/enroll/', views.enroll, name='enroll'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('enrollments/<int:pk>/edit/', views.enrollment_update, name='enrollment_edit'),
    path('statistics/', views.statistics, name='statistics'),
    path('manage/', views.admin_panel, name='admin_panel'),
    path('signup/', views.signup, name='signup'),
    path('login/', auth_views.LoginView.as_view(), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
]
