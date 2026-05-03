from rest_framework import serializers

from .models import NextOfKin, Patient, PatientDocument, PatientVital


class NextOfKinSerializer(serializers.ModelSerializer):
    class Meta:
        model = NextOfKin
        fields = "__all__"
        read_only_fields = ["hospital", "created_by", "created_at", "updated_at", "is_deleted"]


class PatientVitalSerializer(serializers.ModelSerializer):
    class Meta:
        model = PatientVital
        fields = "__all__"
        read_only_fields = ["hospital", "recorded_by", "bmi", "recorded_at", "created_by", "created_at", "updated_at", "is_deleted"]


class PatientDocumentSerializer(serializers.ModelSerializer):
    class Meta:
        model = PatientDocument
        fields = "__all__"
        read_only_fields = ["hospital", "uploaded_by", "uploaded_at", "created_by", "created_at", "updated_at", "is_deleted"]


class PatientListSerializer(serializers.ModelSerializer):
    full_name = serializers.CharField(read_only=True)
    age = serializers.IntegerField(read_only=True)

    class Meta:
        model = Patient
        fields = [
            "id",
            "patient_number",
            "full_name",
            "age",
            "gender",
            "phone",
            "patient_type",
            "blood_group",
            "has_insurance",
            "is_active",
            "registered_at",
        ]


class PatientSerializer(serializers.ModelSerializer):
    full_name = serializers.CharField(read_only=True)
    age = serializers.IntegerField(read_only=True)
    is_minor = serializers.BooleanField(read_only=True)
    next_of_kin = NextOfKinSerializer(many=True, read_only=True)
    latest_vital = serializers.SerializerMethodField(read_only=True)
    next_of_kin_input = NextOfKinSerializer(write_only=True, required=False)

    class Meta:
        model = Patient
        fields = "__all__"
        read_only_fields = ["hospital", "patient_number", "registered_by", "registered_at", "updated_at"]

    def get_latest_vital(self, obj):
        vital = obj.vitals.first()
        return PatientVitalSerializer(vital).data if vital else None
