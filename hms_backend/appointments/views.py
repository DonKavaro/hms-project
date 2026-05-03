from django.db import transaction
from django.db.models import Q
from django.utils import timezone
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import Appointment, Queue
from .serializers import AppointmentListSerializer, AppointmentSerializer, AppointmentUpdateSerializer, QueueSerializer


def api_response(success, message, data=None, errors=None, status_code=status.HTTP_200_OK):
    payload = {"success": success, "message": message}
    if data is not None:
        payload["data"] = data
    if errors is not None:
        payload["errors"] = errors
    return Response(payload, status=status_code)


class AppointmentViewSet(viewsets.ModelViewSet):
    serializer_class = AppointmentSerializer

    def get_queryset(self):
        qs = Appointment.objects.filter(hospital=self.request.user.hospital, is_deleted=False).select_related("patient", "doctor", "department")
        search = self.request.query_params.get("search")
        date = self.request.query_params.get("scheduled_date")
        status_q = self.request.query_params.get("status")
        doctor = self.request.query_params.get("doctor")
        if search:
            qs = qs.filter(
                Q(appointment_number__icontains=search)
                | Q(patient__first_name__icontains=search)
                | Q(patient__last_name__icontains=search)
                | Q(patient__phone__icontains=search)
            )
        if date:
            qs = qs.filter(scheduled_date=date)
        if status_q:
            qs = qs.filter(status=status_q)
        if doctor:
            qs = qs.filter(doctor_id=doctor)
        return qs

    def get_serializer_class(self):
        if self.action == "list":
            return AppointmentListSerializer
        if self.action in ["update", "partial_update"]:
            return AppointmentUpdateSerializer
        return AppointmentSerializer

    @transaction.atomic
    def create(self, request, *args, **kwargs):
        serializer = AppointmentSerializer(data=request.data)
        if serializer.is_valid():
            appointment = serializer.save(hospital=request.user.hospital, status=Appointment.AppointmentStatus.BOOKED, created_by=request.user)
            queue = Queue.objects.create(hospital=request.user.hospital, appointment=appointment, created_by=request.user)
            data = AppointmentSerializer(appointment).data
            data["queue"] = QueueSerializer(queue).data
            return api_response(True, "Appointment booked successfully", data=data, status_code=201)
        return api_response(False, "Validation failed", errors=serializer.errors, status_code=400)

    def list(self, request, *args, **kwargs):
        queryset = self.filter_queryset(self.get_queryset())
        page = self.paginate_queryset(queryset)
        if page is not None:
            return self.get_paginated_response(self.get_serializer(page, many=True).data)
        return api_response(True, "Appointments fetched", data=self.get_serializer(queryset, many=True).data)

    @action(detail=True, methods=["post"], url_path="confirm")
    def confirm(self, request, pk=None):
        appointment = self.get_object()
        appointment.status = Appointment.AppointmentStatus.CONFIRMED
        appointment.save(update_fields=["status", "updated_at"])
        return api_response(True, "Appointment confirmed")

    @action(detail=True, methods=["post"], url_path="check-in")
    def check_in(self, request, pk=None):
        appointment = self.get_object()
        appointment.status = Appointment.AppointmentStatus.IN_QUEUE
        appointment.checked_in_at = timezone.now()
        appointment.save(update_fields=["status", "checked_in_at", "updated_at"])
        if hasattr(appointment, "queue"):
            appointment.queue.status = Queue.QueueStatus.WAITING
            appointment.queue.save(update_fields=["status", "updated_at"])
        return api_response(True, "Patient checked in")

    @action(detail=True, methods=["post"], url_path="cancel")
    def cancel(self, request, pk=None):
        appointment = self.get_object()
        appointment.status = Appointment.AppointmentStatus.CANCELLED
        appointment.save(update_fields=["status", "updated_at"])
        if hasattr(appointment, "queue"):
            appointment.queue.status = Queue.QueueStatus.SKIPPED
            appointment.queue.save(update_fields=["status", "updated_at"])
        return api_response(True, "Appointment cancelled")

    @action(detail=True, methods=["post"], url_path="complete")
    def complete(self, request, pk=None):
        appointment = self.get_object()
        appointment.status = Appointment.AppointmentStatus.COMPLETED
        appointment.completed_at = timezone.now()
        appointment.save(update_fields=["status", "completed_at", "updated_at"])
        if hasattr(appointment, "queue"):
            appointment.queue.status = Queue.QueueStatus.SERVED
            appointment.queue.served_at = timezone.now()
            appointment.queue.save(update_fields=["status", "served_at", "updated_at"])
        return api_response(True, "Appointment completed")


class QueueViewSet(viewsets.ModelViewSet):
    serializer_class = QueueSerializer

    def get_queryset(self):
        qs = Queue.objects.filter(hospital=self.request.user.hospital, is_deleted=False).select_related("appointment", "appointment__patient")
        status_q = self.request.query_params.get("status")
        if status_q:
            qs = qs.filter(status=status_q)
        return qs

    def perform_create(self, serializer):
        serializer.save(hospital=self.request.user.hospital, created_by=self.request.user)

    @action(detail=True, methods=["post"], url_path="call")
    def call(self, request, pk=None):
        queue = self.get_object()
        queue.status = Queue.QueueStatus.CALLED
        queue.called_at = timezone.now()
        queue.save(update_fields=["status", "called_at", "updated_at"])
        appointment = queue.appointment
        appointment.status = Appointment.AppointmentStatus.IN_PROGRESS
        appointment.save(update_fields=["status", "updated_at"])
        return api_response(True, "Queue token called")
