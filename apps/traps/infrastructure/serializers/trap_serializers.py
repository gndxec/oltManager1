from rest_framework import serializers


class IngestTrapSerializer(serializers.Serializer):
    """Para recibir traps desde el listener SNMP o sistemas externos."""
    source_ip = serializers.IPAddressField()
    oid = serializers.CharField(max_length=500)
    varbinds = serializers.DictField(child=serializers.CharField(), required=False, default=dict)
    raw_data = serializers.CharField(required=False, default='')


class TrapResponseSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    olt_id = serializers.IntegerField()
    source_ip = serializers.CharField()
    oid = serializers.CharField()
    trap_type = serializers.CharField()
    severity = serializers.CharField()
    varbinds = serializers.DictField()
    received_at = serializers.DateTimeField()
    processed = serializers.BooleanField()
    processing_error = serializers.CharField(allow_null=True)
