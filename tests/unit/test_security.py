import pytest
from django.test import TestCase
from apps.authentication.models import User
from apps.patients.models import Patient
from datetime import date

@pytest.mark.django_db
class TestUserModel:
    def test_create_user(self):
        user = User.objects.create_user(
            email="medecin@hospital.ci",
            password="Test1234@",
            first_name="Docteur",
            last_name="Test",
            role="medecin"
        )
        assert user.email == "medecin@hospital.ci"
        assert user.role == "medecin"
        assert user.is_active is True

    def test_failed_attempts_lock(self):
        user = User.objects.create_user(
            email="lock@hospital.ci",
            password="Test1234@",
            role="infirmier"
        )
        for _ in range(5):
            user.increment_failed_attempts()
        assert user.failed_attempts == 5
        assert user.locked_until is not None
        assert user.is_locked() is True

    def test_reset_failed_attempts(self):
        user = User.objects.create_user(
            email="reset@hospital.ci",
            password="Test1234@",
            role="secretaire"
        )
        user.increment_failed_attempts()
        user.increment_failed_attempts()
        user.reset_failed_attempts()
        assert user.failed_attempts == 0
        assert user.locked_until is None

    def test_audit_log_immutable(self):
        from apps.audit.models import AuditLog
        log = AuditLog.objects.create(
            action="LOGIN",
            resource="authentication",
            severity="INFO"
        )
        with pytest.raises(PermissionError):
            log.save()

    def test_patient_age_calculation(self):
        patient = Patient(
            nom="Test",
            prenom="Patient",
            date_naissance=date(1990, 1, 1),
            sexe="M",
            numero_dossier="TST-001"
        )
        age = patient.get_age()
        assert age >= 35
