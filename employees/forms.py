from django import forms
from .models import Employee, Department


class EmployeeForm(forms.ModelForm):
    department_name = forms.CharField(
        max_length=100,
        required=False,
        label="Department",
        widget=forms.TextInput(attrs={
            'placeholder': 'e.g. Engineering, HR, Finance',
            'list': 'dept-list',
        })
    )

    class Meta:
        model = Employee
        fields = ['name', 'email', 'position', 'fingerprint_id', 'phone', 'is_active']
        widgets = {
            'name': forms.TextInput(attrs={'placeholder': 'Full Name'}),
            'email': forms.EmailInput(attrs={'placeholder': 'employee@company.com'}),
            'position': forms.TextInput(attrs={'placeholder': 'e.g. Software Engineer'}),
            'fingerprint_id': forms.NumberInput(attrs={'placeholder': 'Biometric Device User ID', 'min': 1}),
            'phone': forms.TextInput(attrs={'placeholder': '+91 9876543210'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.pk and self.instance.department:
            self.fields['department_name'].initial = self.instance.department.name

    def save(self, commit=True):
        instance = super().save(commit=False)
        dept_name = self.cleaned_data.get('department_name', '').strip()
        if dept_name:
            dept, _ = Department.objects.get_or_create(name=dept_name)
            instance.department = dept
        else:
            instance.department = None
        if commit:
            instance.save()
        return instance
