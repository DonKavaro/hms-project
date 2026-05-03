from rest_framework import serializers

from .models import Consultation, ConsultationVital, Prescription, PrescriptionItem, ServiceCatalogue


class ServiceCatalogueSerializer(serializers.ModelSerializer):
    class Meta:
        model = ServiceCatalogue
        fields = "__all__"
        read_only_fields = ["hospital", "code", "created_by", "created_at", "updated_at", "is_deleted"]


class PrescriptionItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = PrescriptionItem
        fields = "__all__"
        read_only_fields = ["hospital", "prescription", "created_by", "created_at", "updated_at", "is_deleted"]


class PrescriptionSerializer(serializers.ModelSerializer):
    items = PrescriptionItemSerializer(many=True, read_only=True)
    item_inputs = PrescriptionItemSerializer(many=True, write_only=True, required=False)

    class Meta:
        model = Prescription
        fields = "__all__"
        read_only_fields = ["hospital", "prescription_number", "issued_at", "created_by", "created_at", "updated_at", "is_deleted"]


class ConsultationVitalSerializer(serializers.ModelSerializer):
    class Meta:
        model = ConsultationVital
        fields = "__all__"
        read_only_fields = ["hospital", "consultation", "created_by", "created_at", "updated_at", "is_deleted"]


class ConsultationSerializer(serializers.ModelSerializer):
    prescriptions = PrescriptionSerializer(many=True, read_only=True)
    vitals = ConsultationVitalSerializer(many=True, read_only=True)

    class Meta:
        model = Consultation
        fields = "__all__"
        read_only_fields = ["hospital", "consultation_number", "started_at", "closed_at", "created_by", "created_at", "updated_at", "is_deleted"]


class ConsultationListSerializer(serializers.ModelSerializer):
    patient_name = serializers.CharField(source="patient.full_name", read_only=True)
    doctor_name = serializers.CharField(source="doctor.full_name", read_only=True)

    class Meta:
        model = Consultation
        fields = ["id", "consultation_number", "patient_name", "doctor_name", "status", "started_at"]
