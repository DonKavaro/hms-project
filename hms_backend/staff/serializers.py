from rest_framework import serializers

from .models import DoctorSchedule, StaffProfile


class StaffProfileSerializer(serializers.ModelSerializer):
    full_name = serializers.CharField(read_only=True)
    is_doctor = serializers.BooleanField(read_only=True)

    class Meta:
        model = StaffProfile
        fields = "__all__"
        read_only_fields = ["hospital", "staff_number", "created_by", "created_at", "updated_at", "is_deleted"]


class DoctorScheduleSerializer(serializers.ModelSerializer):
    doctor_name = serializers.CharField(source="doctor.full_name", read_only=True)

    class Meta:
        model = DoctorSchedule
        fields = "__all__"
        read_only_fields = ["hospital", "created_by", "created_at", "updated_at", "is_deleted"]
