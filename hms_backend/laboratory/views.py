from django.db import transaction
from django.db.models import Count, Q
from django.utils import timezone
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import (
    LabRequest,
    LabRequestTest,
    LabResult,
    LabResultValue,
    LabTest,
    LabTestCategory,
    LabTestParameter,
    SampleCollection,
)
from .serializers import (
    LabRequestListSerializer,
    LabRequestSerializer,
    LabRequestTestSerializer,
    LabResultSerializer,
    LabResultValueSerializer,
    LabTestCategorySerializer,
    LabTestListSerializer,
    LabTestParameterSerializer,
    LabTestSerializer,
    SampleCollectionSerializer,
)


def api_response(success, message, data=None, errors=None, status_code=status.HTTP_200_OK):
    payload = {"success": success, "message": message}
    if data is not None:
        payload["data"] = data
    if errors is not None:
        payload["errors"] = errors
    return Response(payload, status=status_code)


class LabTestCategoryViewSet(viewsets.ModelViewSet):
    serializer_class = LabTestCategorySerializer

    def get_queryset(self):
        return LabTestCategory.objects.filter(hospital=self.request.user.hospital, is_deleted=False)

    def perform_create(self, serializer):
        serializer.save(hospital=self.request.user.hospital, created_by=self.request.user)


class LabTestViewSet(viewsets.ModelViewSet):
    serializer_class = LabTestSerializer

    def get_queryset(self):
        qs = LabTest.objects.filter(hospital=self.request.user.hospital, is_deleted=False).select_related("category")
        category = self.request.query_params.get("category")
        sample_type = self.request.query_params.get("sample_type")
        is_active = self.request.query_params.get("is_active")
        if category:
            qs = qs.filter(category_id=category)
        if sample_type:
            qs = qs.filter(sample_type=sample_type)
        if is_active is not None and is_active != "":
            qs = qs.filter(is_active=is_active.lower() == "true")
        return qs

    def get_serializer_class(self):
        if self.action == "list":
            return LabTestListSerializer
        return LabTestSerializer

    @transaction.atomic
    def create(self, request, *args, **kwargs):
        serializer = LabTestSerializer(data=request.data)
        if not serializer.is_valid():
            return api_response(False, "Validation failed", errors=serializer.errors, status_code=400)
        params = serializer.validated_data.pop("parameter_inputs", [])
        test = serializer.save(hospital=request.user.hospital, created_by=request.user)
        for p in params:
            LabTestParameter.objects.create(hospital=request.user.hospital, test=test, created_by=request.user, **p)
        return api_response(True, "Lab test created", data=LabTestSerializer(test).data, status_code=201)

    @action(detail=False, methods=["get"], url_path="search")
    def search(self, request):
        q = request.query_params.get("q", "").strip()
        qs = self.get_queryset().filter(Q(name__icontains=q) | Q(test_code__icontains=q))
        return api_response(True, "Search results", data=LabTestListSerializer(qs, many=True).data)


class LabRequestViewSet(viewsets.ModelViewSet):
    serializer_class = LabRequestSerializer

    def get_queryset(self):
        qs = LabRequest.objects.filter(hospital=self.request.user.hospital, is_deleted=False).select_related("patient", "doctor", "consultation")
        search = self.request.query_params.get("search")
        status_q = self.request.query_params.get("status")
        priority = self.request.query_params.get("priority")
        doctor = self.request.query_params.get("doctor")
        date_from = self.request.query_params.get("date_from")
        date_to = self.request.query_params.get("date_to")
        patient = self.request.query_params.get("patient")
        if search:
            qs = qs.filter(Q(request_number__icontains=search) | Q(patient__first_name__icontains=search) | Q(patient__last_name__icontains=search))
        if status_q:
            qs = qs.filter(status=status_q)
        if priority:
            qs = qs.filter(priority=priority)
        if doctor:
            qs = qs.filter(doctor_id=doctor)
        if date_from:
            qs = qs.filter(requested_at__date__gte=date_from)
        if date_to:
            qs = qs.filter(requested_at__date__lte=date_to)
        if patient:
            qs = qs.filter(patient_id=patient)
        return qs

    def get_serializer_class(self):
        if self.action == "list":
            return LabRequestListSerializer
        return LabRequestSerializer

    @transaction.atomic
    def create(self, request, *args, **kwargs):
        serializer = LabRequestSerializer(data=request.data)
        if not serializer.is_valid():
            return api_response(False, "Validation failed", errors=serializer.errors, status_code=400)
        tests_data = serializer.validated_data.pop("tests", [])
        req = serializer.save(hospital=request.user.hospital, created_by=request.user)
        for t in tests_data:
            LabRequestTest.objects.create(hospital=request.user.hospital, request=req, created_by=request.user, **t)
        req.recalculate_totals()
        return api_response(True, "Lab request created", data=LabRequestSerializer(req).data, status_code=201)

    @action(detail=True, methods=["post"], url_path="collect-sample")
    def collect_sample(self, request, pk=None):
        req = self.get_object()
        sample = SampleCollection.objects.create(
            hospital=request.user.hospital,
            request=req,
            sample_type=request.data.get("sample_type", "blood"),
            sample_id=request.data.get("sample_id", ""),
            volume=request.data.get("volume", ""),
            collection_site=request.data.get("collection_site", ""),
            collected_by=request.user,
            status=SampleCollection.Status.COLLECTED,
            notes=request.data.get("notes", ""),
            created_by=request.user,
        )
        req.collect_sample()
        return api_response(True, "Sample collected", data=SampleCollectionSerializer(sample).data)

    @action(detail=True, methods=["post"], url_path="start-processing")
    def start_processing(self, request, pk=None):
        req = self.get_object()
        req.start_processing()
        req.tests.filter(status=LabRequestTest.Status.PENDING).update(status=LabRequestTest.Status.PROCESSING)
        return api_response(True, "Request processing started")

    @action(detail=True, methods=["post"], url_path="complete")
    def complete(self, request, pk=None):
        req = self.get_object()
        req.complete()
        return api_response(True, "Request completed")

    @action(detail=True, methods=["post"], url_path="cancel")
    def cancel(self, request, pk=None):
        req = self.get_object()
        req.cancel()
        req.tests.exclude(status=LabRequestTest.Status.COMPLETED).update(status=LabRequestTest.Status.CANCELLED)
        return api_response(True, "Request cancelled")

    @action(detail=True, methods=["get"], url_path="results")
    def results(self, request, pk=None):
        req = self.get_object()
        results = LabResult.objects.filter(hospital=request.user.hospital, request_test__request=req, is_deleted=False)
        return api_response(True, "Results fetched", data=LabResultSerializer(results, many=True).data)

    @action(detail=True, methods=["post"], url_path="enter-results")
    @transaction.atomic
    def enter_results(self, request, pk=None):
        req = self.get_object()
        entries = request.data.get("results", [])
        created = []
        for entry in entries:
            request_test = LabRequestTest.objects.get(id=entry.get("request_test"), request=req, hospital=request.user.hospital)
            result = LabResult.objects.create(
                hospital=request.user.hospital,
                request_test=request_test,
                overall_notes=entry.get("overall_notes", ""),
                created_by=request.user,
            )
            for val in entry.get("values", []):
                LabResultValue.objects.create(
                    hospital=request.user.hospital,
                    result=result,
                    parameter_id=val.get("parameter"),
                    value_numeric=val.get("value_numeric"),
                    value_text=val.get("value_text"),
                    value_boolean=val.get("value_boolean"),
                    notes=val.get("notes", ""),
                    created_by=request.user,
                )
            created.append(result)
        return api_response(True, "Results entered", data=LabResultSerializer(created, many=True).data, status_code=201)


class LabResultViewSet(viewsets.ModelViewSet):
    serializer_class = LabResultSerializer

    def get_queryset(self):
        return LabResult.objects.filter(hospital=self.request.user.hospital, is_deleted=False).select_related("request_test", "request_test__request")

    @action(detail=True, methods=["post"], url_path="finalize")
    def finalize(self, request, pk=None):
        result = self.get_object()
        result.finalize(request.user)
        return api_response(True, "Result finalized", data=LabResultSerializer(result).data)

    @action(detail=True, methods=["post"], url_path="amend")
    def amend(self, request, pk=None):
        result = self.get_object()
        result.status = LabResult.Status.AMENDED
        result.overall_notes = request.data.get("overall_notes", result.overall_notes)
        result.save(update_fields=["status", "overall_notes", "updated_at"])
        return api_response(True, "Result amended", data=LabResultSerializer(result).data)


class SampleCollectionViewSet(viewsets.ModelViewSet):
    serializer_class = SampleCollectionSerializer

    def get_queryset(self):
        return SampleCollection.objects.filter(hospital=self.request.user.hospital, is_deleted=False).select_related("request")

    def perform_create(self, serializer):
        serializer.save(hospital=self.request.user.hospital, collected_by=self.request.user, created_by=self.request.user)


class LabDashboardView(APIView):
    def get(self, request):
        today = timezone.now().date()
        qs = LabRequest.objects.filter(hospital=request.user.hospital, is_deleted=False)
        urgent_pending = qs.filter(priority__in=[LabRequest.Priority.URGENT, LabRequest.Priority.EMERGENCY], status=LabRequest.Status.PENDING)
        tests_by_category = (
            LabRequestTest.objects.filter(hospital=request.user.hospital, is_deleted=False)
            .values("test__category__name")
            .annotate(count=Count("id"))
            .order_by("test__category__name")
        )
        data = {
            "total_requests_today": qs.filter(requested_at__date=today).count(),
            "pending_requests": qs.filter(status=LabRequest.Status.PENDING).count(),
            "processing_requests": qs.filter(status=LabRequest.Status.PROCESSING).count(),
            "completed_today": qs.filter(status=LabRequest.Status.COMPLETED, completed_at__date=today).count(),
            "urgent_pending": urgent_pending.count(),
            "urgent_pending_requests": LabRequestListSerializer(urgent_pending[:10], many=True).data,
            "recent_completed_results": LabResultSerializer(
                LabResult.objects.filter(hospital=request.user.hospital, status=LabResult.Status.FINAL, verified_at__date=today).order_by("-verified_at")[:10],
                many=True,
            ).data,
            "tests_by_category": [
                {"category": row["test__category__name"] or "Uncategorized", "count": row["count"]} for row in tests_by_category
            ],
        }
        return api_response(True, "Laboratory dashboard", data=data)
