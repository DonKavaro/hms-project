from datetime import date

from django.core.exceptions import ValidationError
from django.db import models
from django.db.models import Max

from core.models import Department, HospitalAwareModel, HospitalUser


class StaffProfile(HospitalAwareModel):
    class Specialization(models.TextChoices):
        GENERAL_PRACTITIONER = "general", "General Practitioner"
        SURGEON = "surgeon", "Surgeon"
        PEDIATRICIAN = "pediatric", "Pediatrician"
        GYNECOLOGIST = "gynecologist", "Gynecologist"
        CARDIOLOGIST = "cardiologist", "Cardiologist"
        DERMATOLOGIST = "dermatologist", "Dermatologist"
        ORTHOPEDIC = "orthopedic", "Orthopedic"
        PSYCHIATRIST = "psychiatrist", "Psychiatrist"
        DENTIST = "dentist", "Dentist"
        OPHTHALMOLOGIST = "ophthalmologist", "Ophthalmologist"
        NEUROLOGIST = "neurologist", "Neurologist"
        RADIOLOGIST = "radiologist", "Radiologist"
        ANESTHESIOLOGIST = "anesthesiologist", "Anesthesiologist"
        PHARMACIST = "pharmacist", "Pharmacist"
        LAB_TECHNICIAN = "lab_tech", "Lab Technician"
        NURSE = "nurse", "Nurse"
        OTHER = "other", "Other"

    class StaffType(models.TextChoices):
        DOCTOR = "doctor", "Doctor"
        NURSE = "nurse", "Nurse"
        PHARMACIST = "pharmacist", "Pharmacist"
        LAB_TECH = "lab_tech", "Lab Technician"
        RECEPTIONIST = "receptionist", "Receptionist"
        ADMIN = "admin", "Admin Staff"
        OTHER = "other", "Other"

    user = models.OneToOneField(HospitalUser, on_delete=models.CASCADE, related_name="staff_profile", null=True, blank=True)
    staff_number = models.CharField(max_length=20, unique=True, editable=False)
    staff_type = models.CharField(max_length=20, choices=StaffType.choices)
    specialization = models.CharField(max_length=30, choices=Specialization.choices, null=True, blank=True)
    department = models.ForeignKey(Department, on_delete=models.SET_NULL, null=True, blank=True, related_name="staff")
    license_number = models.CharField(max_length=100, null=True, blank=True)
    license_expiry = models.DateField(null=True, blank=True)
    qualification = models.CharField(max_length=200, null=True, blank=True)
    experience_years = models.IntegerField(default=0)
    consultation_fee = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    bio = models.TextField(null=True, blank=True)
    photo = models.ImageField(upload_to="staff/photos/", null=True, blank=True)
    phone = models.CharField(max_length=20, null=True, blank=True)
    email = models.EmailField(null=True, blank=True)
    is_available = models.BooleanField(default=True)
    is_active = models.BooleanField(default=True)
    joined_date = models.DateField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["staff_number"]
        indexes = [models.Index(fields=["hospital", "staff_type"]), models.Index(fields=["hospital", "is_active"])]

    @property
    def full_name(self):
        if self.user:
            return self.user.get_full_name() or self.user.username
        return self.staff_number

    @property
    def is_doctor(self):
        return self.staff_type == self.StaffType.DOCTOR

    def clean(self):
        if self.experience_years < 0:
            raise ValidationError({"experience_years": "Experience years cannot be negative."})
        if self.license_expiry and self.license_expiry < date.today() and self.staff_type == self.StaffType.DOCTOR:
            raise ValidationError({"license_expiry": "Doctor license expiry cannot be in the past."})

    def save(self, *args, **kwargs):
        if not self.staff_number:
            last_id = StaffProfile.objects.aggregate(last=Max("id"))["last"] or 0
            self.staff_number = f"STF-{last_id + 1:05d}"
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.staff_number} - {self.full_name}"


class DoctorSchedule(HospitalAwareModel):
    class DayOfWeek(models.IntegerChoices):
        MONDAY = 0, "Monday"
        TUESDAY = 1, "Tuesday"
        WEDNESDAY = 2, "Wednesday"
        THURSDAY = 3, "Thursday"
        FRIDAY = 4, "Friday"
        SATURDAY = 5, "Saturday"
        SUNDAY = 6, "Sunday"

    doctor = models.ForeignKey(StaffProfile, on_delete=models.CASCADE, related_name="schedules")
    day_of_week = models.IntegerField(choices=DayOfWeek.choices)
    start_time = models.TimeField()
    end_time = models.TimeField()
    max_patients = models.IntegerField(default=20)
    is_available = models.BooleanField(default=True)

    class Meta:
        ordering = ["doctor", "day_of_week", "start_time"]
        constraints = [models.UniqueConstraint(fields=["hospital", "doctor", "day_of_week", "start_time"], name="unique_doctor_slot")]
        indexes = [models.Index(fields=["hospital", "doctor", "day_of_week"])]

    def clean(self):
        if self.end_time <= self.start_time:
            raise ValidationError({"end_time": "End time must be after start time."})
        if self.max_patients <= 0:
            raise ValidationError({"max_patients": "Max patients must be greater than zero."})
        if self.doctor and not self.doctor.is_doctor:
            raise ValidationError({"doctor": "Schedule can only be assigned to doctor staff type."})

    def __str__(self):
        return f"{self.doctor.full_name} - {self.get_day_of_week_display()}"
