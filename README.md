# 🏥 API REST Sécurisée — Système Hospitalier

![Python](https://img.shields.io/badge/Python-3.12-blue)
![Django](https://img.shields.io/badge/Django-4.2-green)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-17-blue)
![Tests](https://img.shields.io/badge/Tests-15%2F15%20passed-brightgreen)
![Coverage](https://img.shields.io/badge/Coverage-85%25-green)

## Description

API REST sécurisée pour la gestion des dossiers patients, consultations médicales et traçabilité des accès dans un système hospitalier.

## Stack technique

- **Backend** : Python 3.12, Django 4.2, Django REST Framework 3.15
- **Auth** : JWT (simplejwt) + OAuth2
- **Base de données** : PostgreSQL 17
- **Documentation** : Swagger/OpenAPI (drf-spectacular)
- **Tests** : pytest, coverage 85%

## Fonctionnalités

- ✅ Authentification JWT (access 15min, refresh 24h)
- ✅ RBAC — 5 rôles (admin, médecin, infirmier, secrétaire, auditeur)
- ✅ Gestion patients et consultations
- ✅ Journal d'audit immuable
- ✅ Protection XSS/SQL, rate limiting, verrouillage compte
- ✅ Documentation Swagger interactive

## Installation
```bash
git clone https://github.com/ichmochtegrosse-cell/hospital_api.git
cd hospital_api
python3 -m venv venv && source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env  # configurer les variables
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

## Documentation API
```
http://127.0.0.1:8000/api/docs/
```

## Tests
```bash
pytest --cov=apps -v
```
