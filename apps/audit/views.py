from rest_framework import generics, filters
from rest_framework.permissions import IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend
from .models import AuditLog
from .serializers import AuditLogSerializer
from apps.authentication.permissions import IsAuditeur

class AuditLogListView(generics.ListAPIView):
    serializer_class   = AuditLogSerializer
    permission_classes = [IsAuthenticated, IsAuditeur]
    filter_backends    = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields   = ['action', 'severity', 'user_role']
    ordering           = ['-timestamp']

    def get_queryset(self):
        qs = AuditLog.objects.all()
        date_from = self.request.query_params.get('date_from')
        date_to   = self.request.query_params.get('date_to')
        if date_from:
            qs = qs.filter(timestamp__gte=date_from)
        if date_to:
            qs = qs.filter(timestamp__lte=date_to)
        return qs

class AuditLogDetailView(generics.RetrieveAPIView):
    serializer_class   = AuditLogSerializer
    permission_classes = [IsAuthenticated, IsAuditeur]
    queryset           = AuditLog.objects.all()
