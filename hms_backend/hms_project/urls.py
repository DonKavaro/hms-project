from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/", include("core.urls")),
    path("api/patients/", include("patients.urls")),
    path("api/staff/", include("staff.urls")),
    path("api/appointments/", include("appointments.urls")),
    path("api/clinical/", include("clinical.urls")),
    path("api/pharmacy/", include("pharmacy.urls")),
    path("api/laboratory/", include("laboratory.urls")),
    path("api/wards/", include("wards.urls")),
    path("api/billing/", include("billing.urls")),
    path("api/reports/", include("reports.urls")),
]
