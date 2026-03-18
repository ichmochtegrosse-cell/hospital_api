from rest_framework import generics, filters, status
from rest_framework.permissions import IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend
from .models import Patient, Consultation
from .serializers import PatientSerializer, PatientListSerializer, ConsultationSerializer
from apps.authentication.permissions import IsPersonnelMedical, IsMedecin, CanAccessPatientData
from apps.audit.services import AuditService

class PatientListCreateView(generics.ListCreateAPIView):
    permission_classes = [IsAuthenticated, IsPersonnelMedical]
    filter_backends    = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields   = ['sexe', 'is_active']
    search_fields      = ['nom', 'prenom', 'numero_dossier']
    ordering_fields    = ['nom', 'created_at']
    ordering           = ['nom']

    def get_serializer_class(self):
        return PatientListSerializer if self.request.method == 'GET' else PatientSerializer

    def get_queryset(self):
        return Patient.objects.select_related('medecin_ref', 'created_by').filter(is_active=True)

    def perform_create(self, serializer):
        patient = serializer.save(created_by=self.request.user)
        AuditService.log_action(user=self.request.user, action='PATIENT_CREATE',
                                resource='patients', resource_id=patient.id, request=self.request)

class PatientDetailView(generics.RetrieveUpdateDestroyAPIView):
    permission_classes = [IsAuthenticated, CanAccessPatientData]
    serializer_class   = PatientSerializer

    def get_queryset(self):
        return Patient.objects.filter(is_active=True)

    def retrieve(self, request, *args, **kwargs):
        instance = self.get_object()
        AuditService.log_action(user=request.user, action='PATIENT_VIEW',
                                resource='patients', resource_id=instance.id, request=request)
        return super().retrieve(request, *args, **kwargs)

    def perform_update(self, serializer):
        patient = serializer.save()
        AuditService.log_action(user=self.request.user, action='PATIENT_UPDATE',
                                resource='patients', resource_id=patient.id, request=self.request)

    def perform_destroy(self, instance):
        instance.is_active = False
        instance.save(update_fields=['is_active'])
        AuditService.log_action(user=self.request.user, action='PATIENT_DELETE',
                                resource='patients', resource_id=instance.id, request=self.request)

class ConsultationListCreateView(generics.ListCreateAPIView):
    serializer_class   = ConsultationSerializer
    permission_classes = [IsAuthenticated, IsPersonnelMedical]

    def get_queryset(self):
        return Consultation.objects.filter(patient_id=self.kwargs['patient_id'], patient__is_active=True)

    def perform_create(self, serializer):
        patient = Patient.objects.get(pk=self.kwargs['patient_id'], is_active=True)
        serializer.save(medecin=self.request.user, patient=patient)
