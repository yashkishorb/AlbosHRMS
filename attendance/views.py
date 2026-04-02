import json
from django.shortcuts import render, redirect
from django.http import JsonResponse
from django.contrib import messages
from django.utils import timezone
from django.db.models import Count, Q
from datetime import date, timedelta

from .models import AttendanceLog, SyncLog
from .biometric import sync_attendance_from_device, test_device_connection
from employees.models import Employee, Department


def dashboard(request):
    today = timezone.localdate()

    total_employees = Employee.objects.filter(is_active=True).count()

    today_records = AttendanceLog.objects.filter(
        timestamp__date=today
    ).select_related('employee')

    employees_present_today = today_records.values('employee').distinct().count()

    last_sync = SyncLog.objects.first()

    recent_attendance = AttendanceLog.objects.select_related('employee').order_by('-timestamp')[:10]

    context = {
        'total_employees': total_employees,
        'employees_present_today': employees_present_today,
        'last_sync': last_sync,
        'recent_attendance': recent_attendance,
        'today': today,
    }
    return render(request, 'dashboard.html', context)


def sync_attendance(request):
    """Handles the Sync Attendance button click."""
    if request.method != 'POST':
        return redirect('dashboard')

    result = sync_attendance_from_device()

    if result['success']:
        msg = (
            f"Sync complete. "
            f"Fetched: {result['records_fetched']} records, "
            f"New: {result['records_inserted']} inserted, "
            f"Skipped: {result['records_skipped']} duplicates."
        )
        if result['unmapped_ids']:
            msg += f" Warning: {len(result['unmapped_ids'])} device user IDs not mapped to employees: {result['unmapped_ids']}"
        messages.success(request, msg)
    else:
        messages.error(request, f"Sync failed: {result['error']}")

    return redirect('dashboard')


def sync_attendance_ajax(request):
    """AJAX endpoint for sync — returns JSON."""
    if request.method != 'POST':
        return JsonResponse({'error': 'POST required'}, status=405)

    result = sync_attendance_from_device()
    return JsonResponse(result)


def test_connection(request):
    """Quick device connection test — returns JSON."""
    result = test_device_connection()
    return JsonResponse(result)


def attendance_report(request):
    """Daily and filtered attendance report."""
    today = date.today()
    selected_date = request.GET.get('date', str(today))
    emp_filter = request.GET.get('employee', '')
    dept_filter = request.GET.get('dept', '')

    try:
        filter_date = date.fromisoformat(selected_date)
    except ValueError:
        filter_date = today

    logs = AttendanceLog.objects.filter(
        timestamp__date=filter_date
    ).select_related('employee__department').order_by('employee__name', 'timestamp')

    if emp_filter:
        logs = logs.filter(employee__id=emp_filter)

    if dept_filter:
        logs = logs.filter(employee__department__name=dept_filter)

    employees = Employee.objects.filter(is_active=True).order_by('name')
    departments = Department.objects.all()

    # Quick date nav shortcuts
    date_shortcuts = [
        (str(today), 'Today'),
        (str(today - timedelta(days=1)), 'Yesterday'),
        (str(today - timedelta(days=2)), '2 days ago'),
        (str(today - timedelta(days=7)), 'Last week'),
    ]

    context = {
        'logs': logs,
        'filter_date': filter_date,
        'employees': employees,
        'departments': departments,
        'emp_filter': emp_filter,
        'dept_filter': dept_filter,
        'total_records': logs.count(),
        'date_shortcuts': date_shortcuts,
    }
    return render(request, 'attendance/attendance_report.html', context)


def employee_attendance_history(request, pk):
    """Show attendance history for a specific employee."""
    from employees.models import Employee
    from django.shortcuts import get_object_or_404

    employee = get_object_or_404(Employee, pk=pk)

    days_back = int(request.GET.get('days', 30))
    start_date = timezone.localdate() - timedelta(days=days_back)

    logs = AttendanceLog.objects.filter(
        employee=employee,
        timestamp__date__gte=start_date
    ).order_by('-timestamp')

    days_options = [(7, '7d'), (30, '30d'), (60, '60d'), (90, '90d')]

    context = {
        'employee': employee,
        'logs': logs,
        'days_back': days_back,
        'days_options': days_options,
    }
    return render(request, 'attendance/employee_history.html', context)


def sync_logs(request):
    """View all sync operation history."""
    logs = SyncLog.objects.all()[:50]
    return render(request, 'attendance/sync_logs.html', {'logs': logs})
