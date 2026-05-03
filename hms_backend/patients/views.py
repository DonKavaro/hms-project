from django.db import transaction
from django.db.models import Q
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import NextOfKin, Patient, PatientDocument, PatientVital
from .serializers import (
    NextOfKinSerializer,
    PatientDocumentSerializer,
    PatientListSerializer,
    PatientSerializer,
    PatientVitalSerializer,
)


def api_response(success, message, data=None, errors=None, status_code=status.HTTP_200_OK):
    payload = {"success": success, "message": message}
    if data is not None:
        payload["data"] = data
    if errors is not None:
        payload["errors"] = errors
    return Response(payload, status=status_code)


class PatientViewSet(viewsets.ModelViewSet):
    serializer_class = PatientSerializer

    def get_queryset(self):
        qs = Patient.objects.filter(hospital=self.request.user.hospital, is_deleted=False).prefetch_related("next_of_kin", "vitals")
        search = self.request.query_params.get("search")
        gender = self.request.query_params.get("gender")
        patient_type = self.request.query_params.get("patient_type")
        is_active = self.request.query_params.get("is_active")
        blood_group = self.request.query_params.get("blood_group")
        if search:
            qs = qs.filter(
                Q(first_name__icontains=search)
                | Q(middle_name__icontains=search)
                | Q(last_name__icontains=search)
                | Q(phone__icontains=search)
                | Q(patient_number__icontains=search)
            )
        if gender:
            qs = qs.filter(gender=gender)
        if patient_type:
            qs = qs.filter(patient_type=patient_type)
        if is_active is not None and is_active != "":
            qs = qs.filter(is_active=is_active.lower() == "true")
        if blood_group:
            qs = qs.filter(blood_group=blood_group)
        return qs

    def get_serializer_class(self):
        if self.action == "list":
            return PatientListSerializer
        return PatientSerializer

    @transaction.atomic
    def create(self, request, *args, **kwargs):
        serializer = PatientSerializer(data=request.data)
        if serializer.is_valid():
            kin_data = serializer.validated_data.pop("next_of_kin_input", None)
            patient = serializer.save(hospital=request.user.hospital, registered_by=request.user, created_by=request.user)
            if kin_data:
                NextOfKin.objects.create(patient=patient, hospital=request.user.hospital, created_by=request.user, **kin_data)
            return api_response(True, "Patient registered successfully", data=PatientSerializer(patient).data, status_code=201)
        return api_response(False, "Validation failed", errors=serializer.errors, status_code=400)

    @transaction.atomic
    def update(self, request, *args, **kwargs):
        instance = self.get_object()
        serializer = PatientSerializer(instance, data=request.data, partial=kwargs.get("partial", False))
        if serializer.is_valid():
            serializer.save()
            return api_response(True, "Patient updated successfully", data=PatientSerializer(instance).data)
        return api_response(False, "Validation failed", errors=serializer.errors, status_code=400)

    def list(self, request, *args, **kwargs):
        queryset = self.filter_queryset(self.get_queryset())
        page = self.paginate_queryset(queryset)
        if page is not None:
            return self.get_paginated_response(self.get_serializer(page, many=True).data)
        return api_response(True, "Patients fetched", data=self.get_serializer(queryset, many=True).data)

    @action(detail=True, methods=["get", "post"], url_path="vitals")
    def vitals(self, request, pk=None):
        patient = self.get_object()
        if request.method == "GET":
            vitals = PatientVital.objects.filter(hospital=request.user.hospital, patient=patient, is_deleted=False)
            return api_response(True, "Vitals fetched", data=PatientVitalSerializer(vitals, many=True).data)
        serializer = PatientVitalSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save(hospital=request.user.hospital, patient=patient, recorded_by=request.user, created_by=request.user)
            return api_response(True, "Vital recorded successfully", data=serializer.data, status_code=201)
        return api_response(False, "Validation failed", errors=serializer.errors, status_code=400)

    @action(detail=True, methods=["get", "post"], url_path="documents")
    def documents(self, request, pk=None):
        patient = self.get_object()
        if request.method == "GET":
            docs = PatientDocument.objects.filter(hospital=request.user.hospital, patient=patient, is_deleted=False)
            return api_response(True, "Documents fetched", data=PatientDocumentSerializer(docs, many=True).data)
        serializer = PatientDocumentSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save(hospital=request.user.hospital, patient=patient, uploaded_by=request.user, created_by=request.user)
            return api_response(True, "Document uploaded successfully", data=serializer.data, status_code=201)
        return api_response(False, "Validation failed", errors=serializer.errors, status_code=400)

    @action(detail=True, methods=["get", "post"], url_path="next-of-kin")
    def next_of_kin(self, request, pk=None):
        patient = self.get_object()
        if request.method == "GET":
            kin = NextOfKin.objects.filter(hospital=request.user.hospital, patient=patient, is_deleted=False)
            return api_response(True, "Next of kin fetched", data=NextOfKinSerializer(kin, many=True).data)
        serializer = NextOfKinSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save(hospital=request.user.hospital, patient=patient, created_by=request.user)
            return api_response(True, "Next of kin added successfully", data=serializer.data, status_code=201)
        return api_response(False, "Validation failed", errors=serializer.errors, status_code=400)

    @action(detail=True, methods=["get"], url_path="timeline")
    def timeline(self, request, pk=None):
        patient = self.get_object()
        events = [{"type": "registration", "title": "Patient Registered", "date": patient.registered_at}]
        events.extend(
            {"type": "vital", "title": "Vitals Recorded", "date": v.recorded_at, "payload": PatientVitalSerializer(v).data}
            for v in patient.vitals.all()
        )
        events.extend(
            {"type": "document", "title": d.title, "date": d.uploaded_at, "payload": PatientDocumentSerializer(d).data}
            for d in patient.documents.all()
        )
        events.sort(key=lambda x: x["date"], reverse=True)
        return api_response(True, "Patient timeline fetched", data=events)

    @action(detail=True, methods=["post"], url_path="deactivate")
    def deactivate(self, request, pk=None):
        patient = self.get_object()
        patient.is_active = False
        patient.is_deleted = True
        patient.save(update_fields=["is_active", "is_deleted", "updated_at"])
        return api_response(True, "Patient deactivated successfully")
