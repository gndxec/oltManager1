from rest_framework import serializers


class AlarmResponseSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    olt_id = serializers.IntegerField()
    trap_id = serializers.IntegerField()
    title = serializers.CharField()
    description = serializers.CharField()
    severity = serializers.CharField()
    status = serializers.CharField()
    source_ip = serializers.CharField()
    trap_oid = serializers.CharField()
    raised_at = serializers.DateTimeField()
    acknowledged_at = serializers.DateTimeField(allow_null=True)
    acknowledged_by_id = serializers.IntegerField(allow_null=True)
    resolved_at = serializers.DateTimeField(allow_null=True)
    resolved_by_id = serializers.IntegerField(allow_null=True)
    notes = serializers.CharField(allow_null=True)


class AcknowledgeAlarmSerializer(serializers.Serializer):
    notes = serializers.CharField(required=False, allow_blank=True)


class ResolveAlarmSerializer(serializers.Serializer):
    notes = serializers.CharField(required=False, allow_blank=True)


class AlarmSummarySerializer(serializers.Serializer):
    total_active = serializers.IntegerField()
    critical = serializers.IntegerField()
    major = serializers.IntegerField()
    minor = serializers.IntegerField()
    warning = serializers.IntegerField()
    informational = serializers.IntegerField()
