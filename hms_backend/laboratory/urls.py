from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import (
    LabDashboardView,
    LabRequestViewSet,
    LabResultViewSet,
    LabTestCategoryViewSet,
    LabTestViewSet,
    SampleCollectionViewSet,
)

router = DefaultRouter()
router.register(r"tests", LabTestViewSet, basename="lab-tests")
router.register(r"test-categories", LabTestCategoryViewSet, basename="lab-test-categories")
router.register(r"requests", LabRequestViewSet, basename="lab-requests")
router.register(r"results", LabResultViewSet, basename="lab-results")
router.register(r"samples", SampleCollectionViewSet, basename="lab-samples")

urlpatterns = [
    path("", include(router.urls)),
    path("dashboard/", LabDashboardView.as_view(), name="lab-dashboard"),
]
