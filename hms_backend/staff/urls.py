from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import DoctorScheduleViewSet, StaffProfileViewSet

router = DefaultRouter()
router.register("profiles", StaffProfileViewSet, basename="staff-profile")
router.register("schedules", DoctorScheduleViewSet, basename="doctor-schedule")

urlpatterns = [path("", include(router.urls))]
