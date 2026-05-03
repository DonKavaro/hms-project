from django.core.exceptions import ValidationError
from django.db import transaction
from django.db.models import Q
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from clinical.models import Prescription
from staff.models import StaffProfile
from .models import (
    Dispensing,
    DispensingItem,
    Drug,
    DrugCategory,
    DrugPurchase,
    DrugSupplier,
    PharmacyStock,
    StockMovement,
)
from .serializers import (
    DispensingItemSerializer,
    DispensingSerializer,
    DrugBatchSerializer,
    DrugCategorySerializer,
    DrugPurchaseSerializer,
    DrugSerializer,
    DrugSupplierSerializer,
    PharmacyStockSerializer,
    StockMovementSerializer,
)


def api_response(success, message, data=None, errors=None, status_code=status.HTTP_200_OK):
    payload = {"success": success, "message": message}
    if data is not None:
        payload["data"] = data
    if errors is not None:
        payload["errors"] = errors
    return Response(payload, status=status_code)


class DrugCategoryViewSet(viewsets.ModelViewSet):
    serializer_class = DrugCategorySerializer

    def get_queryset(self):
        return DrugCategory.objects.filter(hospital=self.request.user.hospital, is_deleted=False)

    def perform_create(self, serializer):
        serializer.save(hospital=self.request.user.hospital, created_by=self.request.user)


class DrugViewSet(viewsets.ModelViewSet):
    serializer_class = DrugSerializer

    def get_queryset(self):
        qs = Drug.objects.filter(hospital=self.request.user.hospital, is_deleted=False).select_related("category")
        search = self.request.query_params.get("search")
        category = self.request.query_params.get("category")
        is_active = self.request.query_params.get("is_active")
        if search:
            qs = qs.filter(Q(name__icontains=search) | Q(generic_name__icontains=search) | Q(drug_code__icontains=search))
        if category:
            qs = qs.filter(category_id=category)
        if is_active is not None and is_active != "":
            qs = qs.filter(is_active=is_active.lower() == "true")
        return qs

    @transaction.atomic
    def perform_create(self, serializer):
        drug = serializer.save(hospital=self.request.user.hospital, created_by=self.request.user)
        PharmacyStock.objects.get_or_create(hospital=self.request.user.hospital, drug=drug, defaults={"created_by": self.request.user})

    @action(detail=True, methods=["get"], url_path="batches")
    def batches(self, request, pk=None):
        drug = self.get_object()
        batches = drug.batches.filter(hospital=request.user.hospital, is_deleted=False).order_by("expiry_date")
        return api_response(True, "Drug batches fetched", data=DrugBatchSerializer(batches, many=True).data)


class PharmacyStockViewSet(viewsets.ModelViewSet):
    serializer_class = PharmacyStockSerializer

    def get_queryset(self):
        return PharmacyStock.objects.filter(hospital=self.request.user.hospital, is_deleted=False).select_related("drug")

    @action(detail=False, methods=["get"], url_path="low-stock")
    def low_stock(self, request):
        items = [s for s in self.get_queryset() if s.is_low_stock]
        return api_response(True, "Low stock items fetched", data=PharmacyStockSerializer(items, many=True).data)


class DrugSupplierViewSet(viewsets.ModelViewSet):
    serializer_class = DrugSupplierSerializer

    def get_queryset(self):
        return DrugSupplier.objects.filter(hospital=self.request.user.hospital, is_deleted=False)

    def perform_create(self, serializer):
        serializer.save(hospital=self.request.user.hospital, created_by=self.request.user)


class DrugPurchaseViewSet(viewsets.ModelViewSet):
    serializer_class = DrugPurchaseSerializer

    def get_queryset(self):
        return DrugPurchase.objects.filter(hospital=self.request.user.hospital, is_deleted=False).select_related("supplier", "drug")

    @transaction.atomic
    def perform_create(self, serializer):
        purchase = serializer.save(hospital=self.request.user.hospital, created_by=self.request.user)
        purchase.receive(actor=self.request.user)


class DispensingViewSet(viewsets.ModelViewSet):
    serializer_class = DispensingSerializer

    def get_queryset(self):
        qs = Dispensing.objects.filter(hospital=self.request.user.hospital, is_deleted=False).select_related("prescription", "dispensed_by")
        status_q = self.request.query_params.get("status")
        if status_q:
            qs = qs.filter(status=status_q)
        return qs

    @transaction.atomic
    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        if not serializer.is_valid():
            return api_response(False, "Validation failed", errors=serializer.errors, status_code=400)

        item_inputs = serializer.validated_data.pop("item_inputs", [])
        staff_profile = StaffProfile.objects.filter(hospital=self.request.user.hospital, user=self.request.user).first()
        dispensing = serializer.save(hospital=self.request.user.hospital, created_by=self.request.user, dispensed_by=staff_profile)

        for item in item_inputs:
            DispensingItem.objects.create(
                hospital=self.request.user.hospital,
                dispensing=dispensing,
                created_by=self.request.user,
                **item,
            )

        try:
            dispensing.complete(actor=self.request.user)
        except ValidationError as exc:
            return api_response(False, "Validation failed", errors={"detail": [str(exc)]}, status_code=400)
        return api_response(True, "Dispensing recorded successfully", data=DispensingSerializer(dispensing).data, status_code=201)

    @action(detail=True, methods=["post"], url_path="complete")
    def complete(self, request, pk=None):
        dispensing = self.get_object()
        try:
            dispensing.complete(actor=request.user)
        except ValidationError as exc:
            return api_response(False, "Validation failed", errors={"detail": [str(exc)]}, status_code=400)
        return api_response(True, "Dispensing completed", data=DispensingSerializer(dispensing).data)

    @action(detail=True, methods=["post"], url_path="cancel")
    def cancel(self, request, pk=None):
        dispensing = self.get_object()
        try:
            dispensing.cancel(actor=request.user)
        except ValidationError as exc:
            return api_response(False, "Validation failed", errors={"detail": [str(exc)]}, status_code=400)
        return api_response(True, "Dispensing cancelled and stock restored", data=DispensingSerializer(dispensing).data)

    @action(detail=False, methods=["get"], url_path="pending-prescriptions")
    def pending_prescriptions(self, request):
        prescriptions = Prescription.objects.filter(
            hospital=request.user.hospital,
            status__in=[Prescription.Status.ISSUED, Prescription.Status.PARTIALLY_DISPENSED],
            is_deleted=False,
        )
        data = [{"id": p.id, "prescription_number": p.prescription_number, "patient_id": p.patient_id} for p in prescriptions]
        return api_response(True, "Pending prescriptions fetched", data=data)


class DispensingItemViewSet(viewsets.ModelViewSet):
    serializer_class = DispensingItemSerializer

    def get_queryset(self):
        qs = DispensingItem.objects.filter(hospital=self.request.user.hospital, is_deleted=False).select_related("dispensing", "drug", "batch")
        dispensing_id = self.request.query_params.get("dispensing")
        if dispensing_id:
            qs = qs.filter(dispensing_id=dispensing_id)
        return qs


class StockMovementViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = StockMovementSerializer

    def get_queryset(self):
        qs = StockMovement.objects.filter(hospital=self.request.user.hospital, is_deleted=False).select_related("drug", "batch", "dispensing")
        movement_type = self.request.query_params.get("movement_type")
        if movement_type:
            qs = qs.filter(movement_type=movement_type)
        return qs
