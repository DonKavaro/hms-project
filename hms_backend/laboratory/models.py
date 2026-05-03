from datetime import timedelta
from decimal import Decimal

from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models, transaction
from django.db.models import Max, Sum
from django.utils import timezone

from clinical.models import Consultation
from core.models import Department, HospitalAwareModel, TaxSetting
from patients.models import Patient
from staff.models import StaffProfile


class LabTestCategory(HospitalAwareModel):
    name = models.CharField(max_length=100)
    description = models.TextField(null=True, blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        unique_together = ["hospital", "name"]
        ordering = ["name"]

    def __str__(self):
        return self.name


class LabTest(HospitalAwareModel):
    class SampleType(models.TextChoices):
        BLOOD = "blood", "Blood"
        URINE = "urine", "Urine"
        STOOL = "stool", "Stool"
        SPUTUM = "sputum", "Sputum"
        SWAB = "swab", "Swab"
        CSF = "csf", "CSF"
        TISSUE = "tissue", "Tissue"
        FLUID = "fluid", "Body Fluid"
        SEMEN = "semen", "Semen"
        OTHER = "other", "Other"

    class TurnaroundUnit(models.TextChoices):
        MINUTES = "minutes", "Minutes"
        HOURS = "hours", "Hours"
        DAYS = "days", "Days"

    test_code = models.CharField(max_length=20, unique=True, editable=False)
    name = models.CharField(max_length=200)
    short_name = models.CharField(max_length=50, null=True, blank=True)
    category = models.ForeignKey(LabTestCategory, on_delete=models.SET_NULL, null=True, blank=True, related_name="tests")
    sample_type = models.CharField(max_length=20, choices=SampleType.choices, default=SampleType.BLOOD)
    description = models.TextField(null=True, blank=True)
    method = models.CharField(max_length=200, null=True, blank=True)
    price = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    tax = models.ForeignKey(TaxSetting, on_delete=models.SET_NULL, null=True, blank=True)
    turnaround_time = models.IntegerField(default=1)
    turnaround_unit = models.CharField(max_length=20, choices=TurnaroundUnit.choices, default=TurnaroundUnit.HOURS)
    preparation_notes = models.TextField(null=True, blank=True)
    department = models.ForeignKey(Department, on_delete=models.SET_NULL, null=True, blank=True)
    is_active = models.BooleanField(default=True)
    requires_fasting = models.BooleanField(default=False)

    class Meta:
        unique_together = ["hospital", "test_code"]
        ordering = ["name"]

    def save(self, *args, **kwargs):
        if not self.test_code:
            last = LabTest.objects.aggregate(last=Max("id"))["last"] or 0
            self.test_code = f"LAB-{last + 1:05d}"
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.test_code} - {self.name}"


class LabTestParameter(HospitalAwareModel):
    class DataType(models.TextChoices):
        NUMERIC = "numeric", "Numeric"
        TEXT = "text", "Text"
        BOOLEAN = "boolean", "Positive/Negative"
        OPTIONS = "options", "Select Options"

    test = models.ForeignKey(LabTest, on_delete=models.CASCADE, related_name="parameters")
    name = models.CharField(max_length=200)
    short_name = models.CharField(max_length=50, null=True, blank=True)
    data_type = models.CharField(max_length=20, choices=DataType.choices, default=DataType.NUMERIC)
    unit = models.CharField(max_length=50, null=True, blank=True)
    normal_min = models.DecimalField(max_digits=10, decimal_places=4, null=True, blank=True)
    normal_max = models.DecimalField(max_digits=10, decimal_places=4, null=True, blank=True)
    normal_text = models.CharField(max_length=200, null=True, blank=True)
    options = models.JSONField(default=list, blank=True)
    order = models.IntegerField(default=0)
    is_required = models.BooleanField(default=True)

    class Meta:
        ordering = ["order", "name"]
        unique_together = ["test", "name"]

    def __str__(self):
        return f"{self.test.name} - {self.name}"


class LabRequest(HospitalAwareModel):
    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        SAMPLE_COLLECTED = "sample_collected", "Sample Collected"
        PROCESSING = "processing", "Processing"
        COMPLETED = "completed", "Completed"
        CANCELLED = "cancelled", "Cancelled"

    class Priority(models.TextChoices):
        ROUTINE = "routine", "Routine"
        URGENT = "urgent", "Urgent"
        EMERGENCY = "emergency", "Emergency"

    request_number = models.CharField(max_length=20, unique=True, editable=False)
    patient = models.ForeignKey(Patient, on_delete=models.PROTECT, related_name="lab_requests")
    doctor = models.ForeignKey(StaffProfile, on_delete=models.PROTECT, related_name="lab_requests")
    consultation = models.ForeignKey(Consultation, on_delete=models.SET_NULL, null=True, blank=True, related_name="lab_requests")
    department = models.ForeignKey(Department, on_delete=models.SET_NULL, null=True, blank=True)
    status = models.CharField(max_length=30, choices=Status.choices, default=Status.PENDING)
    priority = models.CharField(max_length=20, choices=Priority.choices, default=Priority.ROUTINE)
    clinical_notes = models.TextField(null=True, blank=True)
    requested_at = models.DateTimeField(auto_now_add=True)
    expected_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    is_billed = models.BooleanField(default=False)
    total_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, related_name="lab_requests_created")

    class Meta:
        ordering = ["-requested_at"]
        indexes = [
            models.Index(fields=["hospital", "patient"]),
            models.Index(fields=["hospital", "status"]),
            models.Index(fields=["hospital", "priority"]),
            models.Index(fields=["hospital", "requested_at"]),
        ]

    def save(self, *args, **kwargs):
        if not self.request_number:
            last = LabRequest.objects.aggregate(last=Max("id"))["last"] or 0
            self.request_number = f"LRQ-{last + 1:05d}"
        super().save(*args, **kwargs)

    def recalculate_totals(self):
        self.total_amount = self.tests.aggregate(total=Sum("price"))["total"] or Decimal("0.00")
        max_minutes = 0
        for t in self.tests.select_related("test"):
            if t.test.turnaround_unit == LabTest.TurnaroundUnit.MINUTES:
                mins = t.test.turnaround_time
            elif t.test.turnaround_unit == LabTest.TurnaroundUnit.HOURS:
                mins = t.test.turnaround_time * 60
            else:
                mins = t.test.turnaround_time * 60 * 24
            max_minutes = max(max_minutes, mins)
        self.expected_at = self.requested_at + timedelta(minutes=max_minutes) if self.requested_at and max_minutes else self.expected_at
        self.save(update_fields=["total_amount", "expected_at", "updated_at"])

    def collect_sample(self):
        self.status = self.Status.SAMPLE_COLLECTED
        self.save(update_fields=["status", "updated_at"])

    def start_processing(self):
        self.status = self.Status.PROCESSING
        self.save(update_fields=["status", "updated_at"])

    def complete(self):
        self.status = self.Status.COMPLETED
        self.completed_at = timezone.now()
        self.save(update_fields=["status", "completed_at", "updated_at"])

    def cancel(self):
        self.status = self.Status.CANCELLED
        self.save(update_fields=["status", "updated_at"])

    def __str__(self):
        return self.request_number


class LabRequestTest(HospitalAwareModel):
    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        PROCESSING = "processing", "Processing"
        COMPLETED = "completed", "Completed"
        CANCELLED = "cancelled", "Cancelled"

    request = models.ForeignKey(LabRequest, on_delete=models.CASCADE, related_name="tests")
    test = models.ForeignKey(LabTest, on_delete=models.PROTECT, related_name="request_tests")
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)
    price = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    performed_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="tests_performed")
    performed_at = models.DateTimeField(null=True, blank=True)
    notes = models.TextField(null=True, blank=True)

    class Meta:
        unique_together = ["request", "test"]

    def save(self, *args, **kwargs):
        if not self.price and self.test_id:
            self.price = self.test.price
        if self.request_id:
            self.hospital = self.request.hospital
        super().save(*args, **kwargs)


class LabResult(HospitalAwareModel):
    class Status(models.TextChoices):
        DRAFT = "draft", "Draft"
        FINAL = "final", "Final"
        AMENDED = "amended", "Amended"
        CANCELLED = "cancelled", "Cancelled"

    request_test = models.ForeignKey(LabRequestTest, on_delete=models.CASCADE, related_name="results")
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.DRAFT)
    overall_notes = models.TextField(null=True, blank=True)
    verified_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="results_verified")
    verified_at = models.DateTimeField(null=True, blank=True)
    resulted_at = models.DateTimeField(auto_now_add=True)

    def finalize(self, verified_by):
        self.status = self.Status.FINAL
        self.verified_by = verified_by
        self.verified_at = timezone.now()
        self.save(update_fields=["status", "verified_by", "verified_at", "updated_at"])
        rt = self.request_test
        rt.status = LabRequestTest.Status.COMPLETED
        rt.performed_by = verified_by
        rt.performed_at = timezone.now()
        rt.save(update_fields=["status", "performed_by", "performed_at", "updated_at"])
        req = rt.request
        total = req.tests.count()
        done = req.tests.filter(status=LabRequestTest.Status.COMPLETED).count()
        if done == total and total > 0:
            req.complete()


class LabResultValue(HospitalAwareModel):
    result = models.ForeignKey(LabResult, on_delete=models.CASCADE, related_name="values")
    parameter = models.ForeignKey(LabTestParameter, on_delete=models.PROTECT, related_name="result_values")
    value_numeric = models.DecimalField(max_digits=10, decimal_places=4, null=True, blank=True)
    value_text = models.TextField(null=True, blank=True)
    value_boolean = models.BooleanField(null=True, blank=True)
    is_abnormal = models.BooleanField(default=False)
    abnormal_flag = models.CharField(max_length=10, null=True, blank=True)
    notes = models.TextField(null=True, blank=True)

    def save(self, *args, **kwargs):
        if self.result_id:
            self.hospital = self.result.hospital
        self.is_abnormal = False
        self.abnormal_flag = None
        p = self.parameter
        if p.data_type == LabTestParameter.DataType.NUMERIC and self.value_numeric is not None:
            if p.normal_min is not None and self.value_numeric < p.normal_min:
                self.is_abnormal = True
                self.abnormal_flag = "L"
            if p.normal_max is not None and self.value_numeric > p.normal_max:
                self.is_abnormal = True
                self.abnormal_flag = "H"
        super().save(*args, **kwargs)


class SampleCollection(HospitalAwareModel):
    class Status(models.TextChoices):
        COLLECTED = "collected", "Collected"
        RECEIVED = "received", "Received in Lab"
        REJECTED = "rejected", "Rejected"

    request = models.ForeignKey(LabRequest, on_delete=models.PROTECT, related_name="samples")
    sample_type = models.CharField(max_length=50)
    sample_id = models.CharField(max_length=100, null=True, blank=True)
    volume = models.CharField(max_length=50, null=True, blank=True)
    collection_site = models.CharField(max_length=100, null=True, blank=True)
    collected_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="samples_collected")
    collected_at = models.DateTimeField(auto_now_add=True)
    received_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="samples_received")
    received_at = models.DateTimeField(null=True, blank=True)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.COLLECTED)
    rejection_reason = models.TextField(null=True, blank=True)
    notes = models.TextField(null=True, blank=True)

    def save(self, *args, **kwargs):
        if self.request_id:
            self.hospital = self.request.hospital
        super().save(*args, **kwargs)
