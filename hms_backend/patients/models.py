from datetime import date
from decimal import Decimal

from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from django.db.models import Max

from core.models import HospitalAwareModel


class Patient(HospitalAwareModel):
    class Gender(models.TextChoices):
        MALE = "male", "Male"
        FEMALE = "female", "Female"
        OTHER = "other", "Other"

    class BloodGroup(models.TextChoices):
        A_POS = "A+", "A+"
        A_NEG = "A-", "A-"
        B_POS = "B+", "B+"
        B_NEG = "B-", "B-"
        AB_POS = "AB+", "AB+"
        AB_NEG = "AB-", "AB-"
        O_POS = "O+", "O+"
        O_NEG = "O-", "O-"

    class MaritalStatus(models.TextChoices):
        SINGLE = "single", "Single"
        MARRIED = "married", "Married"
        DIVORCED = "divorced", "Divorced"
        WIDOWED = "widowed", "Widowed"

    class PatientType(models.TextChoices):
        OUTPATIENT = "outpatient", "Outpatient"
        INPATIENT = "inpatient", "Inpatient"
        EMERGENCY = "emergency", "Emergency"

    patient_number = models.CharField(max_length=20, unique=True, editable=False)
    first_name = models.CharField(max_length=100)
    middle_name = models.CharField(max_length=100, null=True, blank=True)
    last_name = models.CharField(max_length=100)
    date_of_birth = models.DateField()
    gender = models.CharField(max_length=10, choices=Gender.choices)
    blood_group = models.CharField(max_length=5, choices=BloodGroup.choices, null=True, blank=True)
    marital_status = models.CharField(max_length=10, choices=MaritalStatus.choices, null=True, blank=True)
    nationality = models.CharField(max_length=100, default="Tanzanian")
    national_id = models.CharField(max_length=50, null=True, blank=True)
    patient_type = models.CharField(max_length=20, choices=PatientType.choices, default=PatientType.OUTPATIENT)
    photo = models.ImageField(upload_to="patients/photos/", null=True, blank=True)
    phone = models.CharField(max_length=20)
    phone_alt = models.CharField(max_length=20, null=True, blank=True)
    email = models.EmailField(null=True, blank=True)
    address = models.TextField(null=True, blank=True)
    city = models.CharField(max_length=100, null=True, blank=True)
    region = models.CharField(max_length=100, null=True, blank=True)
    country = models.CharField(max_length=100, default="Tanzania")
    allergies = models.TextField(null=True, blank=True)
    chronic_conditions = models.TextField(null=True, blank=True)
    current_medications = models.TextField(null=True, blank=True)
    past_surgeries = models.TextField(null=True, blank=True)
    family_history = models.TextField(null=True, blank=True)
    notes = models.TextField(null=True, blank=True)
    has_insurance = models.BooleanField(default=False)
    insurance_provider = models.CharField(max_length=100, null=True, blank=True)
    insurance_number = models.CharField(max_length=100, null=True, blank=True)
    insurance_expiry = models.DateField(null=True, blank=True)
    is_active = models.BooleanField(default=True)
    registered_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    registered_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, related_name="patients_registered"
    )

    class Meta:
        ordering = ["-registered_at"]
        indexes = [models.Index(fields=["hospital", "patient_number"]), models.Index(fields=["hospital", "phone"])]

    @property
    def full_name(self):
        return " ".join(part for part in [self.first_name, self.middle_name, self.last_name] if part).strip()

    @property
    def age(self):
        today = date.today()
        return today.year - self.date_of_birth.year - (
            (today.month, today.day) < (self.date_of_birth.month, self.date_of_birth.day)
        )

    @property
    def is_minor(self):
        return self.age < 18

    def clean(self):
        if self.date_of_birth > date.today():
            raise ValidationError({"date_of_birth": "Date of birth cannot be in the future."})
        if self.has_insurance and not self.insurance_provider:
            raise ValidationError({"insurance_provider": "Insurance provider is required when insurance is enabled."})

    def save(self, *args, **kwargs):
        if not self.patient_number:
            last_id = Patient.objects.aggregate(last=Max("id"))["last"] or 0
            self.patient_number = f"PAT-{last_id + 1:05d}"
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.patient_number} - {self.full_name}"


class NextOfKin(HospitalAwareModel):
    class Relationship(models.TextChoices):
        FATHER = "father", "Father"
        MOTHER = "mother", "Mother"
        SPOUSE = "spouse", "Spouse"
        SIBLING = "sibling", "Sibling"
        CHILD = "child", "Child"
        GUARDIAN = "guardian", "Guardian"
        FRIEND = "friend", "Friend"
        OTHER = "other", "Other"

    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name="next_of_kin")
    full_name = models.CharField(max_length=200)
    relationship = models.CharField(max_length=50, choices=Relationship.choices)
    phone = models.CharField(max_length=20)
    phone_alt = models.CharField(max_length=20, null=True, blank=True)
    email = models.EmailField(null=True, blank=True)
    address = models.TextField(null=True, blank=True)
    is_primary = models.BooleanField(default=False)

    class Meta:
        ordering = ["-is_primary", "-created_at"]
        indexes = [models.Index(fields=["hospital", "patient"])]

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        if self.is_primary:
            NextOfKin.objects.filter(patient=self.patient).exclude(id=self.id).update(is_primary=False)

    def __str__(self):
        return f"{self.full_name} ({self.relationship})"


class PatientVital(HospitalAwareModel):
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name="vitals")
    recorded_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)
    temperature = models.DecimalField(max_digits=4, decimal_places=1, null=True, blank=True)
    blood_pressure_systolic = models.IntegerField(null=True, blank=True)
    blood_pressure_diastolic = models.IntegerField(null=True, blank=True)
    pulse_rate = models.IntegerField(null=True, blank=True)
    respiratory_rate = models.IntegerField(null=True, blank=True)
    oxygen_saturation = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    weight = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    height = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    bmi = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    notes = models.TextField(null=True, blank=True)
    recorded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-recorded_at"]
        indexes = [models.Index(fields=["hospital", "patient", "recorded_at"])]

    def save(self, *args, **kwargs):
        if self.weight and self.height and self.height > 0:
            height_m = Decimal(self.height) / Decimal("100")
            self.bmi = (Decimal(self.weight) / (height_m * height_m)).quantize(Decimal("0.01"))
        super().save(*args, **kwargs)

    def __str__(self):
        return f"Vitals {self.patient.patient_number} @ {self.recorded_at}"


class PatientDocument(HospitalAwareModel):
    class DocumentType(models.TextChoices):
        LAB_RESULT = "lab_result", "Lab Result"
        PRESCRIPTION = "prescription", "Prescription"
        SCAN = "scan", "Scan/X-Ray"
        REFERRAL = "referral", "Referral Letter"
        INSURANCE = "insurance", "Insurance Card"
        ID_COPY = "id_copy", "ID Copy"
        OTHER = "other", "Other"

    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name="documents")
    document_type = models.CharField(max_length=30, choices=DocumentType.choices)
    title = models.CharField(max_length=200)
    file = models.FileField(upload_to="patients/documents/")
    notes = models.TextField(null=True, blank=True)
    uploaded_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-uploaded_at"]
        indexes = [models.Index(fields=["hospital", "patient", "uploaded_at"])]

    def __str__(self):
        return self.title
