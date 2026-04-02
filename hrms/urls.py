from django.contrib import admin
from django.urls import path, include
from django.shortcuts import redirect

urlpatterns = [
    path('', lambda request: redirect('/attendance/dashboard/')),
    path('admin/', admin.site.urls),
    path('employees/', include('employees.urls')),
    path('attendance/', include('attendance.urls')),
]