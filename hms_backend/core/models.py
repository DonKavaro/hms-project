from django.contrib.auth.models import AbstractUser
from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models


class BaseModel(models.Model):
    preserve_case_fields = ()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_active = models.BooleanField(default=True)
    is_deleted = models.BooleanField(default=False)

    class Meta:
        abstract = True

    def save(self, *args, **kwargs):
        for field in self._meta.fields:
            value = getattr(self, field.name)
            if isinstance(field, (models.CharField, models.TextField)) and isinstance(value, str):
                if field.name == "password":
                    continue
                cleaned = value.strip()
                if (
                    field.name not in self.preserve_case_fields
                    and not field.choices
                    and not isinstance(field, models.EmailField)
                ):
                    cleaned = cleaned.title()
                setattr(self, field.name, cleaned)
        super().save(*args, **kwargs)


class HospitalType(models.TextChoices):
    GOVERNMENT = "government", "Government"
    PRIVATE = "private", "Private"
    MISSION = "mission", "Mission"
    CLINIC = "clinic", "Clinic"


class SubscriptionPlan(models.TextChoices):
    BASIC = "basic", "Basic"
    STANDARD = "standard", "Standard"
    PREMIUM = "premium", "Premium"


class Hospital(models.Model):
    name = models.CharField(max_length=255)
    address = models.CharField(max_length=255)
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=15, null=True, blank=True)
    logo = models.ImageField(upload_to="hospital_logos/", null=True, blank=True)
    website = models.URLField(null=True, blank=True)
    registration_number = models.CharField(max_length=100, null=True, blank=True)
    tax_number = models.CharField(max_length=100, null=True, blank=True)
    bed_capacity = models.IntegerField(default=0)
    established_date = models.DateField(null=True, blank=True)
    hospital_type = models.CharField(max_length=20, choices=HospitalType.choices, default=HospitalType.PRIVATE)
    subscription_plan = models.CharField(max_length=20, choices=SubscriptionPlan.choices, default=SubscriptionPlan.BASIC)
    subscription_start = models.DateTimeField(null=True, blank=True)
    subscription_end = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["name"]
        indexes = [models.Index(fields=["name"]), models.Index(fields=["is_active"]), models.Index(fields=["hospital_type"])]

    def clean(self):
        if self.bed_capacity < 0:
            raise ValidationError({"bed_capacity": "Bed capacity cannot be negative."})

    def __str__(self):
        return self.name


class Department(BaseModel):
    hospital = models.ForeignKey(Hospital, on_delete=models.CASCADE, related_name="departments")
    name = models.CharField(max_length=100)
    code = models.CharField(max_length=20)
    description = models.TextField(blank=True, default="")

    class Meta:
        ordering = ["name"]
        constraints = [models.UniqueConstraint(fields=["hospital", "code"], name="unique_department_code_per_hospital")]
        indexes = [models.Index(fields=["hospital", "name"])]

    def __str__(self):
        return f"{self.name} ({self.code})"


class HospitalAwareModel(BaseModel):
    hospital = models.ForeignKey(Hospital, on_delete=models.CASCADE, related_name="%(class)s_set")
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="%(class)s_created_set",
    )

    class Meta:
        abstract = True


class HospitalUser(AbstractUser, BaseModel):
    class Role(models.TextChoices):
        SUPERUSER = "superuser", "Superuser"
        OWNER = "owner", "Owner"
        ADMIN = "admin", "Admin"
        DOCTOR = "doctor", "Doctor"
        NURSE = "nurse", "Nurse"
        PHARMACIST = "pharmacist", "Pharmacist"
        LAB_TECH = "lab_tech", "Lab Tech"
        RECEPTIONIST = "receptionist", "Receptionist"
        CASHIER = "cashier", "Cashier"
        STAFF = "staff", "Staff"

    hospital = models.ForeignKey(Hospital, on_delete=models.SET_NULL, null=True, blank=True, related_name="users")
    role = models.CharField(max_length=20, choices=Role.choices, default=Role.STAFF)
    phone = models.CharField(max_length=15, null=True, blank=True)
    department = models.ForeignKey(Department, on_delete=models.SET_NULL, null=True, blank=True, related_name="users")
    employee_id = models.CharField(max_length=50, null=True, blank=True)
    is_verified = models.BooleanField(default=False)
    must_change_password = models.BooleanField(default=True)
    last_login_ip = models.GenericIPAddressField(null=True, blank=True)
    created_by = models.ForeignKey("self", on_delete=models.SET_NULL, null=True, blank=True, related_name="created_users")

    preserve_case_fields = ("email", "username")

    class Meta:
        ordering = ["username"]
        indexes = [models.Index(fields=["role"]), models.Index(fields=["hospital", "role"]), models.Index(fields=["employee_id"])]

    def clean(self):
        super().clean()
        if self.role != self.Role.SUPERUSER and not self.hospital:
            raise ValidationError({"hospital": "Hospital is required for non-superuser accounts."})

    def __str__(self):
        return self.get_full_name() or self.username


class HospitalSettings(models.Model):
    hospital = models.OneToOneField(Hospital, on_delete=models.CASCADE, related_name="settings")
    currency_code = models.CharField(max_length=10, default="TZS")
    currency_symbol = models.CharField(max_length=10, default="Tsh")
    date_format = models.CharField(max_length=20, default="DD/MM/YYYY")
    time_format = models.CharField(max_length=5, default="12h")
    timezone = models.CharField(max_length=64, default="Africa/Dar_es_Salaam")
    language = models.CharField(max_length=10, default="en")
    appointment_duration = models.IntegerField(default=30)
    working_hours_start = models.TimeField(null=True, blank=True)
    working_hours_end = models.TimeField(null=True, blank=True)
    working_days = models.JSONField(default=dict)
    receipt_header = models.TextField(blank=True, default="")
    receipt_footer = models.TextField(blank=True, default="")
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        indexes = [models.Index(fields=["hospital"])]

    def clean(self):
        if self.appointment_duration <= 0:
            raise ValidationError({"appointment_duration": "Appointment duration must be greater than zero."})

    def __str__(self):
        return f"Settings - {self.hospital.name}"


class TaxSetting(HospitalAwareModel):
    name = models.CharField(max_length=100)
    rate = models.DecimalField(max_digits=10, decimal_places=2)

    class Meta:
        ordering = ["name"]
        indexes = [models.Index(fields=["hospital", "name"])]

    def __str__(self):
        return self.name


class PaymentMethod(HospitalAwareModel):
    name = models.CharField(max_length=100)
    is_default = models.BooleanField(default=False)

    class Meta:
        ordering = ["name"]
        indexes = [models.Index(fields=["hospital", "name"])]

    def __str__(self):
        return self.name


class HospitalPermission(models.Model):
    code = models.CharField(max_length=100, unique=True)
    name = models.CharField(max_length=100)
    category = models.CharField(max_length=50)

    class Meta:
        ordering = ["category", "name"]
        indexes = [models.Index(fields=["category"])]

    def __str__(self):
        return self.name


class HospitalRolePermission(models.Model):
    hospital = models.ForeignKey(Hospital, on_delete=models.CASCADE, related_name="role_permissions")
    role = models.CharField(max_length=20, choices=HospitalUser.Role.choices)
    permission = models.ForeignKey(HospitalPermission, on_delete=models.CASCADE, related_name="role_permissions")
    allowed = models.BooleanField(default=False)

    class Meta:
        unique_together = ("hospital", "role", "permission")
        indexes = [models.Index(fields=["hospital", "role"])]

    def __str__(self):
        return f"{self.hospital.name} - {self.role} - {self.permission.code}"


def has_permission(user, permission_code):
    if user.role in [HospitalUser.Role.SUPERUSER, HospitalUser.Role.OWNER]:
        return True
    return HospitalRolePermission.objects.filter(
        hospital=user.hospital,
        role=user.role,
        permission__code=permission_code,
        allowed=True,
    ).exists()
