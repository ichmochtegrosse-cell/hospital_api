from rest_framework.permissions import BasePermission
from .models import Role

class IsAdmin(BasePermission):
    message = "Accès réservé aux administrateurs."
    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated and request.user.role == Role.ADMIN

class IsMedecin(BasePermission):
    message = "Accès réservé aux médecins."
    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated and request.user.role in [Role.MEDECIN, Role.ADMIN]

class IsPersonnelMedical(BasePermission):
    message = "Accès réservé au personnel médical."
    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated and request.user.role in [Role.MEDECIN, Role.INFIRMIER, Role.ADMIN]

class IsAuditeur(BasePermission):
    message = "Accès réservé aux auditeurs."
    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated and request.user.role in [Role.AUDITEUR, Role.ADMIN]

class CanAccessPatientData(BasePermission):
    message = "Vous n'avez pas accès à ce dossier patient."
    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated
    def has_object_permission(self, request, view, obj):
        user = request.user
        if user.role in [Role.ADMIN, Role.MEDECIN]:
            return True
        if user.role == Role.INFIRMIER and request.method in ('GET', 'HEAD', 'OPTIONS'):
            return True
        if user.role == Role.SECRETAIRE and request.method in ('GET', 'HEAD', 'OPTIONS'):
            return True
        return False
