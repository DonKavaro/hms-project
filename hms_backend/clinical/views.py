from django.db import transaction
from django.db.models import Q
from django.utils import timezone
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import Consultation, ConsultationVital, Prescription, PrescriptionItem, ServiceCatalogue
from .serializers import (
    ConsultationListSerializer,
    ConsultationSerializer,
    ConsultationVitalSerializer,
    PrescriptionItemSerializer,
    PrescriptionSerializer,
    ServiceCatalogueSerializer,
)


def api_response(success, message, data=None, errors=None, status_code=status.HTTP_200_OK):
    payload = {"success": success, "message": message}
    if data is not None:
        payload["data"] = data
    if errors is not None:
        payload["errors"] = errors
    return Response(payload, status=status_code)


class ServiceCatalogueViewSet(viewsets.ModelViewSet):
    serializer_class = ServiceCatalogueSerializer

    def get_queryset(self):
        qs = ServiceCatalogue.objects.filter(hospital=self.request.user.hospital, is_deleted=False)
        service_type = self.request.query_params.get("service_type")
        is_active = self.request.query_params.get("is_active")
        search = self.request.query_params.get("search")
        if service_type:
            qs = qs.filter(service_type=service_type)
        if is_active is not None and is_active != "":
            qs = qs.filter(is_active=is_active.lower() == "true")
        if search:
            qs = qs.filter(Q(name__icontains=search) | Q(code__icontains=search))
        return qs

    def perform_create(self, serializer):
        serializer.save(hospital=self.request.user.hospital, created_by=self.request.user)


class ConsultationViewSet(viewsets.ModelViewSet):
    serializer_class = ConsultationSerializer

    def get_queryset(self):
        qs = Consultation.objects.filter(hospital=self.request.user.hospital, is_deleted=False).select_related("patient", "doctor", "appointment")
        search = self.request.query_params.get("search")
        status_q = self.request.query_params.get("status")
        patient_id = self.request.query_params.get("patient")
        doctor_id = self.request.query_params.get("doctor")
        if search:
            qs = qs.filter(Q(consultation_number__icontains=search) | Q(patient__first_name__icontains=search) | Q(patient__last_name__icontains=search))
        if status_q:
            qs = qs.filter(status=status_q)
        if patient_id:
            qs = qs.filter(patient_id=patient_id)
        if doctor_id:
            qs = qs.filter(doctor_id=doctor_id)
        return qs

    def get_serializer_class(self):
        if self.action == "list":
            return ConsultationListSerializer
        return ConsultationSerializer

    def perform_create(self, serializer):
        serializer.save(hospital=self.request.user.hospital, created_by=self.request.user)

    def list(self, request, *args, **kwargs):
        queryset = self.filter_queryset(self.get_queryset())
        page = self.paginate_queryset(queryset)
        if page is not None:
            return self.get_paginated_response(self.get_serializer(page, many=True).data)
        return api_response(True, "Consultations fetched", data=self.get_serializer(queryset, many=True).data)

    @action(detail=True, methods=["post"], url_path="close")
    def close(self, request, pk=None):
        consultation = self.get_object()
        consultation.status = Consultation.Status.CLOSED
        consultation.closed_at = timezone.now()
        consultation.save(update_fields=["status", "closed_at", "updated_at"])
        return api_response(True, "Consultation closed")

    @action(detail=True, methods=["get", "post"], url_path="vitals")
    def vitals(self, request, pk=None):
        consultation = self.get_object()
        if request.method == "GET":
            vitals = ConsultationVital.objects.filter(hospital=request.user.hospital, consultation=consultation, is_deleted=False)
            return api_response(True, "Consultation vitals fetched", data=ConsultationVitalSerializer(vitals, many=True).data)
        serializer = ConsultationVitalSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save(hospital=request.user.hospital, consultation=consultation, created_by=request.user)
            return api_response(True, "Consultation vitals added", data=serializer.data, status_code=201)
        return api_response(False, "Validation failed", errors=serializer.errors, status_code=400)

    @action(detail=True, methods=["get", "post"], url_path="prescriptions")
    @transaction.atomic
    def prescriptions(self, request, pk=None):
        consultation = self.get_object()
        if request.method == "GET":
            prescriptions = Prescription.objects.filter(hospital=request.user.hospital, consultation=consultation, is_deleted=False)
            return api_response(True, "Prescriptions fetched", data=PrescriptionSerializer(prescriptions, many=True).data)
        serializer = PrescriptionSerializer(data=request.data)
        if serializer.is_valid():
            items = serializer.validated_data.pop("item_inputs", [])
            prescription = serializer.save(
                hospital=request.user.hospital,
                consultation=consultation,
                patient=consultation.patient,
                doctor=consultation.doctor,
                created_by=request.user,
            )
            for item in items:
                PrescriptionItem.objects.create(
                    hospital=request.user.hospital,
                    prescription=prescription,
                    created_by=request.user,
                    **item,
                )
            return api_response(True, "Prescription created", data=PrescriptionSerializer(prescription).data, status_code=201)
        return api_response(False, "Validation failed", errors=serializer.errors, status_code=400)


class PrescriptionViewSet(viewsets.ModelViewSet):
    serializer_class = PrescriptionSerializer

    def get_queryset(self):
        qs = Prescription.objects.filter(hospital=self.request.user.hospital, is_deleted=False).select_related("consultation", "patient", "doctor")
        status_q = self.request.query_params.get("status")
        patient_id = self.request.query_params.get("patient")
        if status_q:
            qs = qs.filter(status=status_q)
        if patient_id:
            qs = qs.filter(patient_id=patient_id)
        return qs

    def perform_create(self, serializer):
        serializer.save(hospital=self.request.user.hospital, created_by=self.request.user)

    @action(detail=True, methods=["post"], url_path="set-status")
    def set_status(self, request, pk=None):
        prescription = self.get_object()
        value = request.data.get("status")
        allowed = [x[0] for x in Prescription.Status.choices]
        if value not in allowed:
            return api_response(False, "Validation failed", errors={"status": ["Invalid status"]}, status_code=400)
        prescription.status = value
        prescription.save(update_fields=["status", "updated_at"])
        return api_response(True, "Prescription status updated", data=PrescriptionSerializer(prescription).data)


class PrescriptionItemViewSet(viewsets.ModelViewSet):
    serializer_class = PrescriptionItemSerializer

    def get_queryset(self):
        qs = PrescriptionItem.objects.filter(hospital=self.request.user.hospital, is_deleted=False).select_related("prescription", "service")
        prescription_id = self.request.query_params.get("prescription")
        if prescription_id:
            qs = qs.filter(prescription_id=prescription_id)
        return qs

    def perform_create(self, serializer):
        serializer.save(hospital=self.request.user.hospital, created_by=self.request.user)
