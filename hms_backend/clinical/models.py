from django.core.exceptions import ValidationError
from django.db import models
from django.db.models import Max

from appointments.models import Appointment
from core.models import HospitalAwareModel
from patients.models import Patient, PatientVital
from staff.models import StaffProfile


class ServiceCatalogue(HospitalAwareModel):
    class ServiceType(models.TextChoices):
        CONSULTATION = "consultation", "Consultation"
        PROCEDURE = "procedure", "Procedure"
        DRUG = "drug", "Drug"
        LAB = "lab", "Laboratory"
        OTHER = "other", "Other"

    code = models.CharField(max_length=20, unique=True, editable=False)
    name = models.CharField(max_length=200)
    service_type = models.CharField(max_length=20, choices=ServiceType.choices, default=ServiceType.CONSULTATION)
    description = models.TextField(blank=True, default="")
    unit_price = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["name"]
        indexes = [models.Index(fields=["hospital", "service_type"]), models.Index(fields=["hospital", "is_active"])]

    def save(self, *args, **kwargs):
        if not self.code:
            last_id = ServiceCatalogue.objects.aggregate(last=Max("id"))["last"] or 0
            self.code = f"SRV-{last_id + 1:05d}"
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.code} - {self.name}"


class Consultation(HospitalAwareModel):
    class Status(models.TextChoices):
        OPEN = "open", "Open"
        CLOSED = "closed", "Closed"

    consultation_number = models.CharField(max_length=20, unique=True, editable=False)
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name="consultations")
    doctor = models.ForeignKey(StaffProfile, on_delete=models.SET_NULL, null=True, blank=True, related_name="consultations")
    appointment = models.ForeignKey(Appointment, on_delete=models.SET_NULL, null=True, blank=True, related_name="consultations")
    chief_complaint = models.TextField(blank=True, default="")
    history_of_present_illness = models.TextField(blank=True, default="")
    examination_notes = models.TextField(blank=True, default="")
    diagnosis = models.TextField(blank=True, default="")
    plan = models.TextField(blank=True, default="")
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.OPEN)
    consultation_fee = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    started_at = models.DateTimeField(auto_now_add=True)
    closed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-started_at"]
        indexes = [models.Index(fields=["hospital", "consultation_number"]), models.Index(fields=["hospital", "patient", "status"])]

    def clean(self):
        if self.doctor and not self.doctor.is_doctor:
            raise ValidationError({"doctor": "Selected staff is not a doctor."})

    def save(self, *args, **kwargs):
        if not self.consultation_number:
            last_id = Consultation.objects.aggregate(last=Max("id"))["last"] or 0
            self.consultation_number = f"CON-{last_id + 1:05d}"
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.consultation_number} - {self.patient.full_name}"


class Prescription(HospitalAwareModel):
    class Status(models.TextChoices):
        DRAFT = "draft", "Draft"
        ISSUED = "issued", "Issued"
        PARTIALLY_DISPENSED = "partially_dispensed", "Partially Dispensed"
        DISPENSED = "dispensed", "Dispensed"
        CANCELLED = "cancelled", "Cancelled"

    prescription_number = models.CharField(max_length=20, unique=True, editable=False)
    consultation = models.ForeignKey(Consultation, on_delete=models.CASCADE, related_name="prescriptions")
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name="prescriptions")
    doctor = models.ForeignKey(StaffProfile, on_delete=models.SET_NULL, null=True, blank=True, related_name="prescriptions")
    status = models.CharField(max_length=30, choices=Status.choices, default=Status.DRAFT)
    notes = models.TextField(blank=True, default="")
    issued_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-issued_at"]
        indexes = [models.Index(fields=["hospital", "prescription_number"]), models.Index(fields=["hospital", "status"])]

    def save(self, *args, **kwargs):
        if not self.prescription_number:
            last_id = Prescription.objects.aggregate(last=Max("id"))["last"] or 0
            self.prescription_number = f"RX-{last_id + 1:05d}"
        super().save(*args, **kwargs)

    def __str__(self):
        return self.prescription_number


class PrescriptionItem(HospitalAwareModel):
    prescription = models.ForeignKey(Prescription, on_delete=models.CASCADE, related_name="items")
    service = models.ForeignKey(ServiceCatalogue, on_delete=models.SET_NULL, null=True, blank=True, related_name="prescription_items")
    drug_name = models.CharField(max_length=200)
    dosage = models.CharField(max_length=100)
    frequency = models.CharField(max_length=100)
    duration = models.CharField(max_length=100)
    quantity = models.IntegerField(default=1)
    instructions = models.TextField(blank=True, default="")

    class Meta:
        ordering = ["id"]
        indexes = [models.Index(fields=["hospital", "prescription"])]

    def clean(self):
        if self.quantity <= 0:
            raise ValidationError({"quantity": "Quantity must be greater than zero."})

    def __str__(self):
        return f"{self.drug_name} x {self.quantity}"


class ConsultationVital(HospitalAwareModel):
    consultation = models.ForeignKey(Consultation, on_delete=models.CASCADE, related_name="vitals")
    patient_vital = models.ForeignKey(PatientVital, on_delete=models.SET_NULL, null=True, blank=True, related_name="consultation_links")
    recorded_notes = models.TextField(blank=True, default="")

    class Meta:
        indexes = [models.Index(fields=["hospital", "consultation"])]

    def __str__(self):
        return f"Vitals - {self.consultation.consultation_number}"
