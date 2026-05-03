from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import DoctorSchedule, StaffProfile
from .serializers import DoctorScheduleSerializer, StaffProfileSerializer


def api_response(success, message, data=None, errors=None, status_code=200):
    payload = {"success": success, "message": message}
    if data is not None:
        payload["data"] = data
    if errors is not None:
        payload["errors"] = errors
    return Response(payload, status=status_code)


class StaffProfileViewSet(viewsets.ModelViewSet):
    serializer_class = StaffProfileSerializer

    def get_queryset(self):
        qs = StaffProfile.objects.filter(hospital=self.request.user.hospital, is_deleted=False).select_related("user", "department")
        staff_type = self.request.query_params.get("staff_type")
        is_active = self.request.query_params.get("is_active")
        if staff_type:
            qs = qs.filter(staff_type=staff_type)
        if is_active is not None and is_active != "":
            qs = qs.filter(is_active=is_active.lower() == "true")
        return qs

    def perform_create(self, serializer):
        serializer.save(hospital=self.request.user.hospital, created_by=self.request.user)


class DoctorScheduleViewSet(viewsets.ModelViewSet):
    serializer_class = DoctorScheduleSerializer

    def get_queryset(self):
        qs = DoctorSchedule.objects.filter(hospital=self.request.user.hospital, is_deleted=False).select_related("doctor")
        doctor_id = self.request.query_params.get("doctor")
        day = self.request.query_params.get("day_of_week")
        if doctor_id:
            qs = qs.filter(doctor_id=doctor_id)
        if day is not None and day != "":
            qs = qs.filter(day_of_week=day)
        return qs

    def perform_create(self, serializer):
        serializer.save(hospital=self.request.user.hospital, created_by=self.request.user)

    @action(detail=False, methods=["get"], url_path="by-doctor")
    def by_doctor(self, request):
        doctor_id = request.query_params.get("doctor")
        schedules = self.get_queryset().filter(doctor_id=doctor_id) if doctor_id else self.get_queryset()
        return api_response(True, "Schedules fetched", data=DoctorScheduleSerializer(schedules, many=True).data)
