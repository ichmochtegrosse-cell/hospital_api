import re
import bleach
from rest_framework import serializers
from .models import Patient, Consultation

def sanitize_input(value):
    if not value:
        return value
    return bleach.clean(str(value), tags=[], strip=True).strip()

class PatientSerializer(serializers.ModelSerializer):
    age = serializers.SerializerMethodField()

    class Meta:
        model  = Patient
        fields = ('id', 'numero_dossier', 'nom', 'prenom', 'date_naissance',
                  'sexe', 'telephone', 'email', 'adresse', 'groupe_sanguin',
                  'allergies', 'antecedents', 'age', 'created_at', 'updated_at')
        read_only_fields = ('id', 'created_at', 'updated_at', 'age')

    def get_age(self, obj):
        return obj.get_age()

    def validate_nom(self, value):
        return sanitize_input(value)

    def validate_prenom(self, value):
        return sanitize_input(value)

    def validate_numero_dossier(self, value):
        cleaned = sanitize_input(value)
        if not re.match(r'^[A-Z0-9\-]{3,20}$', cleaned):
            raise serializers.ValidationError("Format invalide.")
        return cleaned

class PatientListSerializer(serializers.ModelSerializer):
    age = serializers.SerializerMethodField()

    class Meta:
        model  = Patient
        fields = ('id', 'numero_dossier', 'nom', 'prenom', 'date_naissance', 'sexe', 'age')

    def get_age(self, obj):
        return obj.get_age()

class ConsultationSerializer(serializers.ModelSerializer):
    class Meta:
        model  = Consultation
        fields = ('id', 'patient', 'medecin', 'date_heure', 'motif',
                  'diagnostic', 'traitement', 'statut', 'created_at')
        read_only_fields = ('id', 'medecin', 'created_at', 'patient')

    def validate_motif(self, value):
        return sanitize_input(value)
