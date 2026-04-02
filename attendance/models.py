from django.db import models
from employees.models import Employee


class AttendanceLog(models.Model):
    STATUS_CHOICES = [
        ('check-in', 'Check In'),
        ('check-out', 'Check Out'),
        ('break-out', 'Break Out'),
        ('break-in', 'Break In'),
        ('overtime-in', 'Overtime In'),
        ('overtime-out', 'Overtime Out'),
    ]

    employee = models.ForeignKey(
        Employee,
        on_delete=models.CASCADE,
        related_name='attendance_records'
    )
    timestamp = models.DateTimeField()
    device_id = models.CharField(max_length=50, default='S-B8CB')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='check-in')
    raw_user_id = models.IntegerField(help_text="Original user_id from biometric device")

    class Meta:
        ordering = ['-timestamp']
        # Prevent duplicates: same employee, same timestamp
        unique_together = ['employee', 'timestamp']
        verbose_name = 'Attendance Log'
        verbose_name_plural = 'Attendance Logs'

    def __str__(self):
        return f"{self.employee.name} — {self.timestamp.strftime('%Y-%m-%d %H:%M')} ({self.status})"


class SyncLog(models.Model):
    """Tracks each sync operation for audit purposes."""
    STATUS_CHOICES = [
        ('success', 'Success'),
        ('partial', 'Partial Success'),
        ('failed', 'Failed'),
    ]

    synced_at = models.DateTimeField(auto_now_add=True)
    records_fetched = models.IntegerField(default=0)
    records_inserted = models.IntegerField(default=0)
    records_skipped = models.IntegerField(default=0)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='success')
    error_message = models.TextField(blank=True)
    device_ip = models.CharField(max_length=50)

    class Meta:
        ordering = ['-synced_at']

    def __str__(self):
        return f"Sync {self.synced_at.strftime('%Y-%m-%d %H:%M')} — {self.status}"
