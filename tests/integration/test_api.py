import pytest
from rest_framework.test import APIClient
from apps.authentication.models import User

@pytest.fixture
def client():
    return APIClient()

@pytest.fixture
def admin_user(db):
    return User.objects.create_superuser(
        email="test_admin@hospital.ci",
        password="TestAdmin123@",
        first_name="Test", last_name="Admin", role="admin"
    )

@pytest.fixture
def auth_client(client, admin_user):
    client.force_authenticate(user=admin_user)
    return client

@pytest.mark.django_db
class TestAuthentication:
    def test_login_success(self, client, admin_user):
        response = client.post("/api/v1/auth/login/",
            {"email": "test_admin@hospital.ci", "password": "TestAdmin123@"},
            format="json", REMOTE_ADDR="10.0.0.1")
        assert response.status_code == 200
        assert "access" in response.data
        assert response.data["user"]["role"] == "admin"

    def test_login_wrong_password(self, client, admin_user):
        response = client.post("/api/v1/auth/login/",
            {"email": "test_admin@hospital.ci", "password": "WrongPass!"},
            format="json", REMOTE_ADDR="10.0.0.2")
        assert response.status_code in [400, 401]

    def test_profile_requires_auth(self, client):
        response = client.get("/api/v1/auth/profile/")
        assert response.status_code == 401

    def test_profile_with_auth(self, auth_client):
        response = auth_client.get("/api/v1/auth/profile/")
        assert response.status_code == 200
        assert response.data["email"] == "test_admin@hospital.ci"

@pytest.mark.django_db
class TestPatients:
    def test_create_patient(self, auth_client):
        response = auth_client.post("/api/v1/patients/", {
            "nom": "Diallo", "prenom": "Moussa",
            "date_naissance": "1985-03-10",
            "sexe": "M", "numero_dossier": "PAT-TEST-001"
        }, format="json")
        assert response.status_code == 201
        assert response.data["nom"] == "Diallo"

    def test_list_patients_requires_auth(self, client):
        response = client.get("/api/v1/patients/")
        assert response.status_code == 401

    def test_list_patients_with_auth(self, auth_client):
        response = auth_client.get("/api/v1/patients/")
        assert response.status_code == 200

    def test_invalid_dossier_format(self, auth_client):
        response = auth_client.post("/api/v1/patients/", {
            "nom": "Test", "prenom": "Test",
            "date_naissance": "2000-01-01",
            "sexe": "F", "numero_dossier": "invalid!!"
        }, format="json")
        assert response.status_code == 400

@pytest.mark.django_db
class TestAudit:
    def test_audit_requires_auth(self, client):
        response = client.get("/api/v1/audit/")
        assert response.status_code == 401

    def test_audit_accessible_to_admin(self, auth_client):
        response = auth_client.get("/api/v1/audit/")
        assert response.status_code == 200
        assert isinstance(response.data, list)
