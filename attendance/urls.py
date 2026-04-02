from django.urls import path
from . import views
from django.shortcuts import redirect

urlpatterns = [
    path('', lambda request: redirect('dashboard/')),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('sync/', views.sync_attendance, name='sync_attendance'),
    path('sync/ajax/', views.sync_attendance_ajax, name='sync_attendance_ajax'),
    path('test-connection/', views.test_connection, name='test_connection'),
    path('report/', views.attendance_report, name='attendance_report'),
    path('history/<int:pk>/', views.employee_attendance_history, name='employee_attendance_history'),
    path('sync-logs/', views.sync_logs, name='sync_logs'),
]