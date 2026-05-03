from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import AppointmentViewSet, QueueViewSet

router = DefaultRouter()
router.register("queue", QueueViewSet, basename="queue")
router.register("", AppointmentViewSet, basename="appointment")

urlpatterns = [path("", include(router.urls))]
