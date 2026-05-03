from rest_framework import serializers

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


class LabTestParameterSerializer(serializers.ModelSerializer):
    class Meta:
        model = LabTestParameter
        fields = "__all__"
        read_only_fields = ["hospital", "created_by", "created_at", "updated_at", "is_deleted"]


class LabTestCategorySerializer(serializers.ModelSerializer):
    tests_count = serializers.IntegerField(source="tests.count", read_only=True)

    class Meta:
        model = LabTestCategory
        fields = "__all__"
        read_only_fields = ["hospital", "created_by", "created_at", "updated_at", "is_deleted"]


class LabTestSerializer(serializers.ModelSerializer):
    parameters = LabTestParameterSerializer(many=True, read_only=True)
    parameter_inputs = LabTestParameterSerializer(many=True, write_only=True, required=False)
    category_detail = LabTestCategorySerializer(source="category", read_only=True)

    class Meta:
        model = LabTest
        fields = "__all__"
        read_only_fields = ["hospital", "test_code", "created_by", "created_at", "updated_at", "is_deleted"]


class LabTestListSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source="category.name", read_only=True)

    class Meta:
        model = LabTest
        fields = ["id", "test_code", "name", "category_name", "sample_type", "price", "turnaround_time", "turnaround_unit", "is_active"]


class LabRequestTestSerializer(serializers.ModelSerializer):
    test_detail = LabTestListSerializer(source="test", read_only=True)

    class Meta:
        model = LabRequestTest
        fields = "__all__"
        read_only_fields = ["hospital", "price", "created_by", "created_at", "updated_at", "is_deleted"]


class LabRequestSerializer(serializers.ModelSerializer):
    tests = LabRequestTestSerializer(many=True, required=False)
    patient_summary = serializers.SerializerMethodField(read_only=True)
    doctor_summary = serializers.SerializerMethodField(read_only=True)

    class Meta:
        model = LabRequest
        fields = "__all__"
        read_only_fields = ["hospital", "request_number", "requested_at", "total_amount", "expected_at", "completed_at", "created_by"]

    def get_patient_summary(self, obj):
        return {"id": obj.patient_id, "name": obj.patient.full_name, "patient_number": obj.patient.patient_number}

    def get_doctor_summary(self, obj):
        return {"id": obj.doctor_id, "name": obj.doctor.full_name}


class LabRequestListSerializer(serializers.ModelSerializer):
    patient_name = serializers.CharField(source="patient.full_name", read_only=True)
    doctor_name = serializers.CharField(source="doctor.full_name", read_only=True)
    tests_count = serializers.IntegerField(source="tests.count", read_only=True)

    class Meta:
        model = LabRequest
        fields = ["id", "request_number", "patient_name", "doctor_name", "tests_count", "priority", "status", "requested_at"]


class LabResultValueSerializer(serializers.ModelSerializer):
    parameter_detail = LabTestParameterSerializer(source="parameter", read_only=True)

    class Meta:
        model = LabResultValue
        fields = "__all__"
        read_only_fields = ["hospital", "is_abnormal", "abnormal_flag", "created_by", "created_at", "updated_at", "is_deleted"]


class LabResultSerializer(serializers.ModelSerializer):
    values = LabResultValueSerializer(many=True, required=False)

    class Meta:
        model = LabResult
        fields = "__all__"
        read_only_fields = ["hospital", "verified_by", "verified_at", "resulted_at", "created_by", "created_at", "updated_at", "is_deleted"]


class SampleCollectionSerializer(serializers.ModelSerializer):
    class Meta:
        model = SampleCollection
        fields = "__all__"
        read_only_fields = ["hospital", "collected_by", "collected_at", "created_by", "created_at", "updated_at", "is_deleted"]
