from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import (
    DepartmentViewSet,
    DashboardView,
    HospitalProfileView,
    HospitalSettingsView,
    HospitalUserViewSet,
    LoginView,
    PaymentMethodViewSet,
    PermissionViewSet,
    RolePermissionViewSet,
    TaxSettingViewSet,
)

router = DefaultRouter()
router.register("users", HospitalUserViewSet, basename="users")
router.register("permissions", PermissionViewSet, basename="permissions")
router.register("role-permissions", RolePermissionViewSet, basename="role-permissions")
router.register("settings/taxes", TaxSettingViewSet, basename="settings-taxes")
router.register("settings/payment-methods", PaymentMethodViewSet, basename="settings-payment-methods")
router.register("settings/departments", DepartmentViewSet, basename="settings-departments")

urlpatterns = [
    path("auth/login/", LoginView.as_view(), name="login"),
    path("dashboard/", DashboardView.as_view(), name="dashboard"),
    path("hospital/", HospitalProfileView.as_view(), name="hospital-profile"),
    path("hospital/settings/", HospitalSettingsView.as_view(), name="hospital-settings"),
    path("", include(router.urls)),
]
