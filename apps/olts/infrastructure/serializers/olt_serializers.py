from rest_framework import serializers


class CreateOltSerializer(serializers.Serializer):
    name = serializers.CharField(max_length=100)
    ip_address = serializers.IPAddressField()
    password = serializers.CharField(max_length=255, write_only=True)
    snmp_port = serializers.IntegerField(min_value=1, max_value=65535, default=161)
    ssh_port = serializers.IntegerField(min_value=1, max_value=65535, default=22)


class UpdateOltSerializer(serializers.Serializer):
    name = serializers.CharField(max_length=100, required=False)
    ip_address = serializers.IPAddressField(required=False)
    password = serializers.CharField(max_length=255, write_only=True, required=False)
    snmp_port = serializers.IntegerField(min_value=1, max_value=65535, required=False)
    ssh_port = serializers.IntegerField(min_value=1, max_value=65535, required=False)
    is_active = serializers.BooleanField(required=False)


class OltResponseSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    name = serializers.CharField()
    ip_address = serializers.CharField()
    snmp_port = serializers.IntegerField()
    ssh_port = serializers.IntegerField()
    is_active = serializers.BooleanField()
    registered_at = serializers.DateTimeField()
    created_by_id = serializers.IntegerField(allow_null=True)
