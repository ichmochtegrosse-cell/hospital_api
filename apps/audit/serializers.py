from rest_framework import serializers
from .models import AuditLog

class AuditLogSerializer(serializers.ModelSerializer):
    class Meta:
        model  = AuditLog
        fields = ('id', 'user_email', 'user_role', 'action', 'resource', 'resource_id',
                  'ip_address', 'http_method', 'endpoint', 'status_code', 'severity',
                  'details', 'timestamp')
        read_only_fields = fields
