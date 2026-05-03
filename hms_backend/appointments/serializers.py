from rest_framework import serializers

from .models import Appointment, Queue


class QueueSerializer(serializers.ModelSerializer):
    class Meta:
        model = Queue
        fields = "__all__"
        read_only_fields = ["hospital", "token_number", "called_at", "served_at", "created_by", "created_at", "updated_at", "is_deleted"]


class AppointmentSerializer(serializers.ModelSerializer):
    patient_name = serializers.CharField(source="patient.full_name", read_only=True)
    doctor_name = serializers.CharField(source="doctor.full_name", read_only=True)
    queue = QueueSerializer(read_only=True)

    class Meta:
        model = Appointment
        fields = "__all__"
        read_only_fields = ["hospital", "appointment_number", "status", "checked_in_at", "completed_at", "created_by", "created_at", "updated_at", "is_deleted"]


class AppointmentUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Appointment
        fields = ["doctor", "department", "appointment_type", "scheduled_date", "scheduled_time", "duration", "reason", "notes", "status"]


class AppointmentListSerializer(serializers.ModelSerializer):
    patient_name = serializers.CharField(source="patient.full_name", read_only=True)
    doctor_name = serializers.CharField(source="doctor.full_name", read_only=True)

    class Meta:
        model = Appointment
        fields = ["id", "appointment_number", "patient_name", "doctor_name", "appointment_type", "status", "scheduled_date", "scheduled_time", "duration"]
