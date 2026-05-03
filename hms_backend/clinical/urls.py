from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import ConsultationViewSet, PrescriptionItemViewSet, PrescriptionViewSet, ServiceCatalogueViewSet

router = DefaultRouter()
router.register("services", ServiceCatalogueViewSet, basename="clinical-services")
router.register("consultations", ConsultationViewSet, basename="consultations")
router.register("prescriptions", PrescriptionViewSet, basename="prescriptions")
router.register("prescription-items", PrescriptionItemViewSet, basename="prescription-items")

urlpatterns = [path("", include(router.urls))]
