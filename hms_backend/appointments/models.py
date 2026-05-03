from datetime import date

from django.core.exceptions import ValidationError
from django.db import models
from django.db.models import Max

from core.models import Department, HospitalAwareModel
from patients.models import Patient
from staff.models import StaffProfile


class Appointment(HospitalAwareModel):
    class AppointmentType(models.TextChoices):
        WALK_IN = "walk_in", "Walk-In"
        ROUTINE = "routine", "Routine"
        FOLLOW_UP = "follow_up", "Follow Up"
        EMERGENCY = "emergency", "Emergency"

    class AppointmentStatus(models.TextChoices):
        BOOKED = "booked", "Booked"
        CONFIRMED = "confirmed", "Confirmed"
        IN_QUEUE = "in_queue", "In Queue"
        IN_PROGRESS = "in_progress", "In Progress"
        COMPLETED = "completed", "Completed"
        CANCELLED = "cancelled", "Cancelled"
        NO_SHOW = "no_show", "No Show"

    appointment_number = models.CharField(max_length=20, unique=True, editable=False)
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name="appointments")
    doctor = models.ForeignKey(StaffProfile, on_delete=models.SET_NULL, null=True, blank=True, related_name="appointments")
    department = models.ForeignKey(Department, on_delete=models.SET_NULL, null=True, blank=True, related_name="appointments")
    appointment_type = models.CharField(max_length=20, choices=AppointmentType.choices, default=AppointmentType.ROUTINE)
    status = models.CharField(max_length=20, choices=AppointmentStatus.choices, default=AppointmentStatus.BOOKED)
    scheduled_date = models.DateField()
    scheduled_time = models.TimeField()
    duration = models.IntegerField(default=30)
    reason = models.TextField(blank=True, default="")
    notes = models.TextField(blank=True, default="")
    checked_in_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-scheduled_date", "-scheduled_time"]
        indexes = [
            models.Index(fields=["hospital", "appointment_number"]),
            models.Index(fields=["hospital", "scheduled_date", "status"]),
            models.Index(fields=["hospital", "doctor", "scheduled_date"]),
        ]

    def clean(self):
        if self.scheduled_date < date.today() and self.status in [self.AppointmentStatus.BOOKED, self.AppointmentStatus.CONFIRMED]:
            raise ValidationError({"scheduled_date": "Scheduled date cannot be in the past for active bookings."})
        if self.duration <= 0:
            raise ValidationError({"duration": "Duration must be greater than zero."})

    def save(self, *args, **kwargs):
        if not self.appointment_number:
            last_id = Appointment.objects.aggregate(last=Max("id"))["last"] or 0
            self.appointment_number = f"APT-{last_id + 1:05d}"
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.appointment_number} - {self.patient.full_name}"


class Queue(HospitalAwareModel):
    class QueueStatus(models.TextChoices):
        WAITING = "waiting", "Waiting"
        CALLED = "called", "Called"
        SKIPPED = "skipped", "Skipped"
        SERVED = "served", "Served"

    appointment = models.OneToOneField(Appointment, on_delete=models.CASCADE, related_name="queue")
    token_number = models.CharField(max_length=20, editable=False)
    status = models.CharField(max_length=20, choices=QueueStatus.choices, default=QueueStatus.WAITING)
    called_at = models.DateTimeField(null=True, blank=True)
    served_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["token_number"]
        indexes = [models.Index(fields=["hospital", "status"]), models.Index(fields=["hospital", "token_number"])]

    def save(self, *args, **kwargs):
        if not self.token_number:
            next_id = (Queue.objects.filter(hospital=self.hospital).count() or 0) + 1
            self.token_number = f"Q-{next_id:04d}"
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.token_number} - {self.appointment.appointment_number}"
