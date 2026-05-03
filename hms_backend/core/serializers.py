from django.contrib.auth import get_user_model
from rest_framework import serializers

from .models import (
    Department,
    Hospital,
    HospitalPermission,
    HospitalRolePermission,
    HospitalSettings,
    PaymentMethod,
    TaxSetting,
)

User = get_user_model()


class HospitalSerializer(serializers.ModelSerializer):
    class Meta:
        model = Hospital
        fields = "__all__"
        read_only_fields = ["created_at"]


class HospitalSettingsSerializer(serializers.ModelSerializer):
    class Meta:
        model = HospitalSettings
        fields = "__all__"
        read_only_fields = ["hospital", "updated_at"]


class DepartmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Department
        fields = "__all__"
        read_only_fields = ["hospital", "created_at", "updated_at", "is_deleted"]


class HospitalUserSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, required=False, min_length=8)

    class Meta:
        model = User
        fields = [
            "id",
            "username",
            "first_name",
            "last_name",
            "email",
            "phone",
            "hospital",
            "role",
            "department",
            "employee_id",
            "is_verified",
            "must_change_password",
            "last_login_ip",
            "created_by",
            "is_active",
            "password",
            "last_login",
        ]
        read_only_fields = ["id", "hospital", "created_by", "last_login_ip", "last_login"]

    def create(self, validated_data):
        password = validated_data.pop("password")
        user = User(**validated_data)
        user.set_password(password)
        user.full_clean()
        user.save()
        return user

    def update(self, instance, validated_data):
        password = validated_data.pop("password", None)
        for key, value in validated_data.items():
            setattr(instance, key, value)
        if password:
            instance.set_password(password)
        instance.full_clean()
        instance.save()
        return instance


class HospitalPermissionSerializer(serializers.ModelSerializer):
    class Meta:
        model = HospitalPermission
        fields = "__all__"


class HospitalRolePermissionSerializer(serializers.ModelSerializer):
    permission_code = serializers.CharField(source="permission.code", read_only=True)
    permission_name = serializers.CharField(source="permission.name", read_only=True)
    permission_category = serializers.CharField(source="permission.category", read_only=True)

    class Meta:
        model = HospitalRolePermission
        fields = [
            "id",
            "hospital",
            "role",
            "permission",
            "allowed",
            "permission_code",
            "permission_name",
            "permission_category",
        ]
        read_only_fields = ["hospital"]


class TaxSettingSerializer(serializers.ModelSerializer):
    class Meta:
        model = TaxSetting
        fields = "__all__"
        read_only_fields = ["hospital", "created_by", "created_at", "updated_at", "is_deleted"]


class PaymentMethodSerializer(serializers.ModelSerializer):
    class Meta:
        model = PaymentMethod
        fields = "__all__"
        read_only_fields = ["hospital", "created_by", "created_at", "updated_at", "is_deleted"]
