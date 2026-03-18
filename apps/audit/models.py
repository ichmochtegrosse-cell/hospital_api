from django.db import models
from django.conf import settings
from django.utils import timezone

class AuditLog(models.Model):
    class Action(models.TextChoices):
        LOGIN               = 'LOGIN',               'Connexion'
        LOGOUT              = 'LOGOUT',              'Déconnexion'
        LOGIN_FAILED        = 'LOGIN_FAILED',        'Échec connexion'
        USER_CREATED        = 'USER_CREATED',        'Utilisateur créé'
        PATIENT_CREATE      = 'PATIENT_CREATE',      'Patient créé'
        PATIENT_VIEW        = 'PATIENT_VIEW',        'Dossier consulté'
        PATIENT_UPDATE      = 'PATIENT_UPDATE',      'Dossier modifié'
        PATIENT_DELETE      = 'PATIENT_DELETE',      'Dossier supprimé'
        CONSULTATION_CREATE = 'CONSULTATION_CREATE', 'Consultation créée'
        PERMISSION_DENIED   = 'PERMISSION_DENIED',   'Accès refusé'

    class Severity(models.TextChoices):
        INFO     = 'INFO',     'Information'
        WARNING  = 'WARNING',  'Avertissement'
        CRITICAL = 'CRITICAL', 'Critique'

    user        = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, related_name='audit_logs')
    user_email  = models.EmailField(blank=True)
    user_role   = models.CharField(max_length=20, blank=True)
    action      = models.CharField(max_length=30, choices=Action.choices, db_index=True)
    resource    = models.CharField(max_length=50, db_index=True)
    resource_id = models.PositiveIntegerField(null=True, blank=True)
    ip_address  = models.GenericIPAddressField(null=True, blank=True)
    user_agent  = models.CharField(max_length=500, blank=True)
    http_method = models.CharField(max_length=10, blank=True)
    endpoint    = models.CharField(max_length=255, blank=True)
    status_code = models.PositiveSmallIntegerField(null=True, blank=True)
    details     = models.JSONField(default=dict, blank=True)
    severity    = models.CharField(max_length=10, choices=Severity.choices, default=Severity.INFO)
    timestamp   = models.DateTimeField(default=timezone.now, db_index=True)

    class Meta:
        db_table = 'audit_logs'
        ordering = ['-timestamp']

    def __str__(self):
        return f"[{self.timestamp:%Y-%m-%d %H:%M}] {self.user_email} — {self.action}"

    def save(self, *args, **kwargs):
        if self.pk:
            raise PermissionError("Les journaux d'audit sont immuables.")
        super().save(*args, **kwargs)
