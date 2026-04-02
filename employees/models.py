from django.db import models


class Department(models.Model):
    name = models.CharField(max_length=100, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name


class Employee(models.Model):
    name = models.CharField(max_length=150)
    email = models.EmailField(unique=True)
    department = models.ForeignKey(
        Department, on_delete=models.SET_NULL, null=True, blank=True, related_name='employees'
    )
    position = models.CharField(max_length=100)
    fingerprint_id = models.IntegerField(
        unique=True,
        help_text="Must match the User ID stored in the biometric device"
    )
    phone = models.CharField(max_length=20, blank=True)
    date_joined = models.DateField(auto_now_add=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return f"{self.name} (ID: {self.fingerprint_id})"

    def get_today_attendance(self):
        from django.utils import timezone
        today = timezone.localdate()
        return self.attendance_records.filter(timestamp__date=today).order_by('timestamp')
