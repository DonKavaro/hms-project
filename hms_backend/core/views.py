from django.contrib.auth import get_user_model
from django.db import transaction
from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework import permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken

from .models import (
    Department,
    HospitalPermission,
    HospitalRolePermission,
    HospitalSettings,
    PaymentMethod,
    TaxSetting,
)
from .serializers import (
    DepartmentSerializer,
    HospitalPermissionSerializer,
    HospitalRolePermissionSerializer,
    HospitalSettingsSerializer,
    HospitalSerializer,
    HospitalUserSerializer,
    PaymentMethodSerializer,
    TaxSettingSerializer,
)

User = get_user_model()

DEFAULT_PERMISSIONS = [
    ("can_register_patient", "Register Patient", "Patients"),
    ("can_view_patient", "View Patient", "Patients"),
    ("can_edit_patient", "Edit Patient", "Patients"),
    ("can_delete_patient", "Delete Patient", "Patients"),
    ("can_book_appointment", "Book Appointment", "Appointments"),
    ("can_cancel_appointment", "Cancel Appointment", "Appointments"),
    ("can_view_appointments", "View Appointments", "Appointments"),
    ("can_create_consultation", "Create Consultation", "Clinical"),
    ("can_view_consultation", "View Consultation", "Clinical"),
    ("can_write_prescription", "Write Prescription", "Clinical"),
    ("can_view_drugs", "View Drugs", "Pharmacy"),
    ("can_dispense_drug", "Dispense Drug", "Pharmacy"),
    ("can_manage_pharmacy", "Manage Pharmacy", "Pharmacy"),
    ("can_request_lab", "Request Lab", "Laboratory"),
    ("can_enter_results", "Enter Results", "Laboratory"),
    ("can_view_results", "View Results", "Laboratory"),
    ("can_admit_patient", "Admit Patient", "Wards"),
    ("can_discharge_patient", "Discharge Patient", "Wards"),
    ("can_manage_wards", "Manage Wards", "Wards"),
    ("can_create_bill", "Create Bill", "Billing"),
    ("can_receive_payment", "Receive Payment", "Billing"),
    ("can_view_reports", "View Reports", "Billing"),
    ("can_apply_discount", "Apply Discount", "Billing"),
    ("can_manage_users", "Manage Users", "Settings"),
    ("can_manage_roles", "Manage Roles", "Settings"),
    ("can_manage_settings", "Manage Settings", "Settings"),
]


def api_response(success, message, data=None, errors=None, status_code=status.HTTP_200_OK):
    payload = {"success": success, "message": message}
    if data is not None:
        payload["data"] = data
    if errors is not None:
        payload["errors"] = errors
    return Response(payload, status=status_code)


def seed_permissions():
    for code, name, category in DEFAULT_PERMISSIONS:
        HospitalPermission.objects.get_or_create(code=code, defaults={"name": name, "category": category})


class LoginView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        username = request.data.get("username", "").strip()
        password = request.data.get("password", "")
        user = User.objects.filter(username=username).first()
        if not user:
            return api_response(False, "Invalid credentials", errors={"detail": ["Invalid login"]}, status_code=401)
        if not user.check_password(password):
            return api_response(False, "Invalid credentials", errors={"detail": ["Invalid login"]}, status_code=401)
        if not user.is_active:
            return api_response(False, "Account is deactivated", errors={"detail": ["Account disabled"]}, status_code=401)
        if not user.is_superuser:
            if hasattr(user, "is_verified") and not user.is_verified:
                return api_response(False, "Account not verified", errors={"detail": ["Not verified"]}, status_code=401)
            if hasattr(user, "must_change_password") and user.must_change_password:
                return api_response(False, "Must change password", errors={"detail": ["Change password"]}, status_code=401)
        user.last_login_ip = request.META.get("REMOTE_ADDR")
        user.save(update_fields=["last_login_ip"])
        refresh = RefreshToken.for_user(user)
        return api_response(
            True,
            "Login successful",
            data={"access": str(refresh.access_token), "refresh": str(refresh), "user": HospitalUserSerializer(user).data},
        )


class DashboardView(APIView):
    def get(self, request):
        from patients.models import Patient
        from laboratory.models import LabRequest

        now = timezone.now()
        today = now.date()
        month_start = today.replace(day=1)
        queryset = Patient.objects.filter(hospital=request.user.hospital, is_deleted=False)
        lab_qs = LabRequest.objects.filter(hospital=request.user.hospital, is_deleted=False)
        data = {
            "total_patients": queryset.count(),
            "new_patients_today": queryset.filter(registered_at__date=today).count(),
            "new_patients_month": queryset.filter(registered_at__date__gte=month_start).count(),
            "patients_by_type": {
                "outpatient": queryset.filter(patient_type=Patient.PatientType.OUTPATIENT).count(),
                "inpatient": queryset.filter(patient_type=Patient.PatientType.INPATIENT).count(),
                "emergency": queryset.filter(patient_type=Patient.PatientType.EMERGENCY).count(),
            },
            "pending_lab_requests": lab_qs.filter(status=LabRequest.Status.PENDING).count(),
            "urgent_lab_requests": lab_qs.filter(priority__in=[LabRequest.Priority.URGENT, LabRequest.Priority.EMERGENCY], status=LabRequest.Status.PENDING).count(),
            "lab_completed_today": lab_qs.filter(status=LabRequest.Status.COMPLETED, completed_at__date=today).count(),
        }
        return api_response(True, "Dashboard stats fetched", data=data)


class HospitalProfileView(APIView):
    def get(self, request):
        serializer = HospitalSerializer(request.user.hospital)
        return api_response(True, "Hospital profile retrieved", data=serializer.data)

    def put(self, request):
        serializer = HospitalSerializer(request.user.hospital, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return api_response(True, "Hospital profile updated", data=serializer.data)
        return api_response(False, "Validation failed", errors=serializer.errors, status_code=400)


class HospitalSettingsView(APIView):
    def get(self, request):
        settings_obj, _ = HospitalSettings.objects.get_or_create(hospital=request.user.hospital)
        return api_response(True, "Hospital settings retrieved", data=HospitalSettingsSerializer(settings_obj).data)

    def put(self, request):
        settings_obj, _ = HospitalSettings.objects.get_or_create(hospital=request.user.hospital)
        serializer = HospitalSettingsSerializer(settings_obj, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return api_response(True, "Hospital settings updated", data=serializer.data)
        return api_response(False, "Validation failed", errors=serializer.errors, status_code=400)


class HospitalUserViewSet(viewsets.ModelViewSet):
    serializer_class = HospitalUserSerializer

    def get_queryset(self):
        if self.request.user.role == User.Role.SUPERUSER:
            return User.objects.filter(is_deleted=False).select_related("hospital", "department")
        return User.objects.filter(hospital=self.request.user.hospital, is_deleted=False).select_related("hospital", "department")

    @transaction.atomic
    def perform_create(self, serializer):
        serializer.save(hospital=self.request.user.hospital, created_by=self.request.user)

    def destroy(self, request, *args, **kwargs):
        user = self.get_object()
        user.is_active = False
        user.is_deleted = True
        user.save(update_fields=["is_active", "is_deleted"])
        return api_response(True, "User deactivated")

    @action(detail=False, methods=["get"])
    def me(self, request):
        return api_response(True, "User profile", data=HospitalUserSerializer(request.user).data)

    @action(detail=True, methods=["post"], url_path="reset-password")
    def reset_password(self, request, pk=None):
        user = self.get_object()
        new_password = request.data.get("password", "")
        if len(new_password) < 8:
            return api_response(False, "Validation failed", errors={"password": ["Minimum 8 characters."]}, status_code=400)
        user.set_password(new_password)
        user.must_change_password = True
        user.save(update_fields=["password", "must_change_password"])
        return api_response(True, "Password reset successful")

    @action(detail=True, methods=["post"], url_path="toggle-status")
    def toggle_status(self, request, pk=None):
        user = self.get_object()
        user.is_active = not user.is_active
        user.save(update_fields=["is_active"])
        return api_response(True, "User status updated", data={"is_active": user.is_active})


class PermissionViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = HospitalPermissionSerializer
    queryset = HospitalPermission.objects.all()

    def list(self, request, *args, **kwargs):
        seed_permissions()
        return super().list(request, *args, **kwargs)


class RolePermissionViewSet(viewsets.GenericViewSet):
    serializer_class = HospitalRolePermissionSerializer
    queryset = HospitalRolePermission.objects.all()

    def list(self, request):
        seed_permissions()
        role = request.query_params.get("role")
        queryset = HospitalRolePermission.objects.filter(hospital=request.user.hospital).select_related("permission")
        if role:
            queryset = queryset.filter(role=role)
        serializer = self.get_serializer(queryset, many=True)
        return api_response(True, "Role permissions retrieved", data=serializer.data)

    def create(self, request):
        serializer = self.get_serializer(data=request.data)
        if serializer.is_valid():
            serializer.save(hospital=request.user.hospital)
            return api_response(True, "Role permission saved", data=serializer.data, status_code=201)
        return api_response(False, "Validation failed", errors=serializer.errors, status_code=400)

    @action(detail=False, methods=["post"], url_path="bulk-update")
    def bulk_update(self, request):
        items = request.data.get("permissions", [])
        role = request.data.get("role")
        if not role:
            return api_response(False, "Validation failed", errors={"role": ["Role is required."]}, status_code=400)
        for item in items:
            permission = get_object_or_404(HospitalPermission, code=item.get("code"))
            HospitalRolePermission.objects.update_or_create(
                hospital=request.user.hospital,
                role=role,
                permission=permission,
                defaults={"allowed": bool(item.get("allowed"))},
            )
        return api_response(True, "Role permissions updated")


class TaxSettingViewSet(viewsets.ModelViewSet):
    serializer_class = TaxSettingSerializer

    def get_queryset(self):
        return TaxSetting.objects.filter(hospital=self.request.user.hospital, is_deleted=False)

    def perform_create(self, serializer):
        serializer.save(hospital=self.request.user.hospital, created_by=self.request.user)


class PaymentMethodViewSet(viewsets.ModelViewSet):
    serializer_class = PaymentMethodSerializer

    def get_queryset(self):
        return PaymentMethod.objects.filter(hospital=self.request.user.hospital, is_deleted=False)

    def perform_create(self, serializer):
        serializer.save(hospital=self.request.user.hospital, created_by=self.request.user)


class DepartmentViewSet(viewsets.ModelViewSet):
    serializer_class = DepartmentSerializer

    def get_queryset(self):
        return Department.objects.filter(hospital=self.request.user.hospital, is_deleted=False)

    def perform_create(self, serializer):
        serializer.save(hospital=self.request.user.hospital, created_by=self.request.user)
