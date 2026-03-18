from django.db import models
from django.conf import settings
from django.utils import timezone

class Patient(models.Model):
    class Sexe(models.TextChoices):
        MASCULIN = 'M', 'Masculin'
        FEMININ  = 'F', 'Féminin'
        AUTRE    = 'A', 'Autre'

    numero_dossier = models.CharField(max_length=20, unique=True, db_index=True)
    nom            = models.CharField(max_length=100)
    prenom         = models.CharField(max_length=100)
    date_naissance = models.DateField()
    sexe           = models.CharField(max_length=1, choices=Sexe.choices)
    telephone      = models.CharField(max_length=20, blank=True)
    email          = models.EmailField(blank=True)
    adresse        = models.TextField(blank=True)
    groupe_sanguin = models.CharField(max_length=3, blank=True)
    allergies      = models.TextField(blank=True)
    antecedents    = models.TextField(blank=True)
    medecin_ref    = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name='patients')
    created_by     = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, related_name='patients_crees')
    created_at     = models.DateTimeField(auto_now_add=True)
    updated_at     = models.DateTimeField(auto_now=True)
    is_active      = models.BooleanField(default=True)

    class Meta:
        db_table = 'patients'
        ordering = ['nom', 'prenom']

    def __str__(self):
        return f"{self.nom} {self.prenom} — {self.numero_dossier}"

    def get_age(self):
        today = timezone.now().date()
        b = self.date_naissance
        return today.year - b.year - ((today.month, today.day) < (b.month, b.day))

class Consultation(models.Model):
    class Statut(models.TextChoices):
        EN_COURS = 'en_cours', 'En cours'
        TERMINEE = 'terminee', 'Terminée'
        ANNULEE  = 'annulee',  'Annulée'

    patient    = models.ForeignKey(Patient, on_delete=models.PROTECT, related_name='consultations')
    medecin    = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name='consultations')
    date_heure = models.DateTimeField()
    motif      = models.CharField(max_length=255)
    diagnostic = models.TextField(blank=True)
    traitement = models.TextField(blank=True)
    statut     = models.CharField(max_length=20, choices=Statut.choices, default=Statut.EN_COURS)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'consultations'
        ordering = ['-date_heure']
