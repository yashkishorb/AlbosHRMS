from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.db.models import Q
from .models import Employee, Department
from .forms import EmployeeForm


def employee_list(request):
    search_query = request.GET.get('q', '')
    dept_filter = request.GET.get('dept', '')

    employees = Employee.objects.select_related('department').all()

    if search_query:
        employees = employees.filter(
            Q(name__icontains=search_query) |
            Q(email__icontains=search_query) |
            Q(position__icontains=search_query)
        )

    if dept_filter:
        employees = employees.filter(department__name=dept_filter)

    departments = Department.objects.all()

    context = {
        'employees': employees,
        'departments': departments,
        'search_query': search_query,
        'dept_filter': dept_filter,
        'total_count': employees.count(),
    }
    return render(request, 'employees/employee_list.html', context)


def employee_add(request):
    departments = Department.objects.all()
    if request.method == 'POST':
        form = EmployeeForm(request.POST)
        if form.is_valid():
            employee = form.save()
            messages.success(request, f'Employee "{employee.name}" added successfully.')
            return redirect('employee_list')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = EmployeeForm()

    return render(request, 'employees/employee_form.html', {
        'form': form,
        'title': 'Add New Employee',
        'departments': departments,
        'action': 'Add',
    })


def employee_edit(request, pk):
    employee = get_object_or_404(Employee, pk=pk)
    departments = Department.objects.all()

    if request.method == 'POST':
        form = EmployeeForm(request.POST, instance=employee)
        if form.is_valid():
            form.save()
            messages.success(request, f'Employee "{employee.name}" updated successfully.')
            return redirect('employee_list')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = EmployeeForm(instance=employee)

    return render(request, 'employees/employee_form.html', {
        'form': form,
        'employee': employee,
        'title': f'Edit Employee — {employee.name}',
        'departments': departments,
        'action': 'Update',
    })


def employee_delete(request, pk):
    employee = get_object_or_404(Employee, pk=pk)

    if request.method == 'POST':
        name = employee.name
        employee.delete()
        messages.success(request, f'Employee "{name}" deleted successfully.')
        return redirect('employee_list')

    return render(request, 'employees/employee_confirm_delete.html', {'employee': employee})


def employee_detail(request, pk):
    employee = get_object_or_404(Employee.objects.select_related('department'), pk=pk)
    attendance_records = employee.attendance_records.order_by('-timestamp')[:30]

    context = {
        'employee': employee,
        'attendance_records': attendance_records,
    }
    return render(request, 'employees/employee_detail.html', context)
