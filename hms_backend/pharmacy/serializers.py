from rest_framework import serializers

from .models import (
    Dispensing,
    DispensingItem,
    Drug,
    DrugBatch,
    DrugCategory,
    DrugPurchase,
    DrugSupplier,
    PharmacyStock,
    StockMovement,
)


class DrugCategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = DrugCategory
        fields = "__all__"
        read_only_fields = ["hospital", "created_by", "created_at", "updated_at", "is_deleted"]


class DrugSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source="category.name", read_only=True)
    current_stock = serializers.IntegerField(read_only=True)

    class Meta:
        model = Drug
        fields = "__all__"
        read_only_fields = ["hospital", "drug_code", "created_by", "created_at", "updated_at", "is_deleted"]


class DrugBatchSerializer(serializers.ModelSerializer):
    drug_name = serializers.CharField(source="drug.name", read_only=True)

    class Meta:
        model = DrugBatch
        fields = "__all__"
        read_only_fields = ["hospital", "created_by", "created_at", "updated_at", "is_deleted"]


class PharmacyStockSerializer(serializers.ModelSerializer):
    drug_name = serializers.CharField(source="drug.name", read_only=True)
    is_low_stock = serializers.BooleanField(read_only=True)

    class Meta:
        model = PharmacyStock
        fields = "__all__"
        read_only_fields = ["hospital", "created_by", "created_at", "updated_at", "is_deleted", "is_low_stock"]


class DrugSupplierSerializer(serializers.ModelSerializer):
    class Meta:
        model = DrugSupplier
        fields = "__all__"
        read_only_fields = ["hospital", "created_by", "created_at", "updated_at", "is_deleted"]


class DrugPurchaseSerializer(serializers.ModelSerializer):
    class Meta:
        model = DrugPurchase
        fields = "__all__"
        read_only_fields = ["hospital", "purchase_number", "total_cost", "is_received", "created_by", "created_at", "updated_at", "is_deleted"]


class DispensingItemSerializer(serializers.ModelSerializer):
    drug_name = serializers.CharField(source="drug.name", read_only=True)
    batch_number = serializers.CharField(source="batch.batch_number", read_only=True)

    class Meta:
        model = DispensingItem
        fields = "__all__"
        read_only_fields = ["hospital", "dispensing", "line_total", "created_by", "created_at", "updated_at", "is_deleted", "drug_name", "batch_number"]


class DispensingSerializer(serializers.ModelSerializer):
    prescription_number = serializers.CharField(source="prescription.prescription_number", read_only=True)
    items = DispensingItemSerializer(many=True, read_only=True)
    item_inputs = DispensingItemSerializer(many=True, write_only=True, required=False)

    class Meta:
        model = Dispensing
        fields = "__all__"
        read_only_fields = [
            "hospital",
            "dispense_number",
            "status",
            "total_amount",
            "dispensed_at",
            "is_cancelled",
            "cancelled_at",
            "created_by",
            "created_at",
            "updated_at",
            "is_deleted",
        ]


class StockMovementSerializer(serializers.ModelSerializer):
    drug_name = serializers.CharField(source="drug.name", read_only=True)
    batch_number = serializers.CharField(source="batch.batch_number", read_only=True)

    class Meta:
        model = StockMovement
        fields = "__all__"
        read_only_fields = ["hospital", "created_by", "created_at", "updated_at", "is_deleted"]
