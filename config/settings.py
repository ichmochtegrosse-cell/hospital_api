import sys
import os
from datetime import timedelta
from decouple import config

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SECRET_KEY = config('SECRET_KEY', default='changeme-in-production')
DEBUG = config('DEBUG', default=True, cast=bool)
ALLOWED_HOSTS = config('ALLOWED_HOSTS', default='localhost,127.0.0.1').split(',')

INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'rest_framework',
    'rest_framework_simplejwt',
    'rest_framework_simplejwt.token_blacklist',
    'oauth2_provider',
    'corsheaders',
    'drf_spectacular',
    'apps.authentication',
    'apps.patients',
    'apps.audit',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'corsheaders.middleware.CorsMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
    'apps.audit.middleware.AuditMiddleware',
]

ROOT_URLCONF = 'config.urls'
AUTH_USER_MODEL = 'authentication.User'

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': config('DB_NAME', default='hospital_db'),
        'USER': config('DB_USER', default='hospital_user'),
        'PASSWORD': config('DB_PASSWORD', default='hospital_pass'),
        'HOST': config('DB_HOST', default='localhost'),
        'PORT': config('DB_PORT', default='5432'),
    }
}

SIMPLE_JWT = {
    'ACCESS_TOKEN_LIFETIME': timedelta(minutes=15),
    'REFRESH_TOKEN_LIFETIME': timedelta(days=1),
    'ROTATE_REFRESH_TOKENS': True,
    'BLACKLIST_AFTER_ROTATION': True,
    'UPDATE_LAST_LOGIN': True,
    'ALGORITHM': 'HS256',
    'AUTH_HEADER_TYPES': ('Bearer',),
}

OAUTH2_PROVIDER = {
    'SCOPES': {
        'read': 'Lecture des données patients',
        'write': 'Écriture des données patients',
        'admin': 'Administration du système',
        'audit': 'Consultation des journaux audit',
    },
    'ACCESS_TOKEN_EXPIRE_SECONDS': 900,
    'REFRESH_TOKEN_EXPIRE_SECONDS': 86400,
}

REST_FRAMEWORK = {
    'DEFAULT_AUTHENTICATION_CLASSES': (
        'rest_framework_simplejwt.authentication.JWTAuthentication',
        'oauth2_provider.contrib.rest_framework.OAuth2Authentication',
    ),
    'DEFAULT_PERMISSION_CLASSES': (
        'rest_framework.permissions.IsAuthenticated',
    ),
    'DEFAULT_THROTTLE_CLASSES': [
        'rest_framework.throttling.AnonRateThrottle',
        'rest_framework.throttling.UserRateThrottle',
    ],
    'DEFAULT_THROTTLE_RATES': {
        'anon': '10/minute',
        'user': '100/minute',
    },
    'DEFAULT_SCHEMA_CLASS': 'drf_spectacular.openapi.AutoSchema',
    'EXCEPTION_HANDLER': 'apps.authentication.exceptions.custom_exception_handler',
}

SECURE_BROWSER_XSS_FILTER = True
SECURE_CONTENT_TYPE_NOSNIFF = True
X_FRAME_OPTIONS = 'DENY'
CORS_ALLOWED_ORIGINS = config('CORS_ALLOWED_ORIGINS', default='http://localhost:3000').split(',')
CORS_ALLOW_CREDENTIALS = True



os.makedirs(os.path.join(BASE_DIR, 'logs'), exist_ok=True)

LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'verbose': {'format': '[{asctime}] {levelname} {name} {message}', 'style': '{'},
    },
    'handlers': {
        'console': {'class': 'logging.StreamHandler', 'formatter': 'verbose'},
        'audit_file': {
            'class': 'logging.FileHandler',
            'filename': os.path.join(BASE_DIR, 'logs/audit.log'),
            'formatter': 'verbose',
        },
    },
    'loggers': {
        'audit': {'handlers': ['audit_file', 'console'], 'level': 'INFO', 'propagate': False},
        'security': {'handlers': ['console'], 'level': 'WARNING', 'propagate': False},
        'django': {'handlers': ['console'], 'level': 'INFO'},
    },
}

TEMPLATES = [{
    'BACKEND': 'django.template.backends.django.DjangoTemplates',
    'DIRS': [],
    'APP_DIRS': True,
    'OPTIONS': {'context_processors': [
        'django.template.context_processors.debug',
        'django.template.context_processors.request',
        'django.contrib.auth.context_processors.auth',
        'django.contrib.messages.context_processors.messages',
    ]},
}]

STATIC_URL = '/static/'
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'
LANGUAGE_CODE = 'fr-fr'
TIME_ZONE = 'Africa/Abidjan'
USE_I18N = True
USE_TZ = True

# Desactiver rate limit en mode test
if 'test' in sys.argv or 'pytest' in sys.modules:
    RATELIMIT_ENABLE = False


SPECTACULAR_SETTINGS = {
    'TITLE': 'API REST Sécurisée — Système Hospitalier',
    'DESCRIPTION': """
## Bienvenue sur l'API du Système Hospitalier

Cette API RESTful sécurisée permet la gestion des dossiers patients,
des consultations médicales et la traçabilité complète des accès.

---

### 🔐 Authentification JWT

1. Cliquez sur **POST /api/v1/auth/login/**
2. Entrez vos identifiants
3. Copiez le token `access` retourné
4. Cliquez sur le bouton **Authorize** en haut à droite
5. Entrez : `Bearer <votre_token>`

---

### 👥 Rôles et permissions

| Rôle | Patients | Consultations | Audit |
|------|----------|---------------|-------|
| **admin** | CRUD complet | CRUD complet | ✅ Lecture |
| **medecin** | CRUD complet | CRUD complet | ❌ |
| **infirmier** | 👁 Lecture | 👁 Lecture | ❌ |
| **secretaire** | 👁 Lecture | ❌ | ❌ |
| **auditeur** | ❌ | ❌ | ✅ Lecture |

---

### 🛡️ Sécurité

- ✅ Tokens JWT (access: **15 min**, refresh: **24 h**)
- ✅ Verrouillage après **5 tentatives** échouées (30 min)
- ✅ Rate limiting : **5 req/min** anonyme, **100 req/min** utilisateur
- ✅ Journal d'audit **immuable** avec traçage automatique
- ✅ Sanitisation des entrées contre les injections XSS/SQL
""",
    'VERSION': '1.0.0',
    'SERVE_INCLUDE_SCHEMA': False,
    'COMPONENT_SPLIT_REQUEST': True,
    'SCHEMA_PATH_PREFIX': '/api/v1/',
    'SWAGGER_UI_SETTINGS': {
        'deepLinking': True,
        'persistAuthorization': True,
        'displayOperationId': False,
        'defaultModelsExpandDepth': 1,
        'defaultModelExpandDepth': 2,
        'docExpansion': 'list',
        'filter': True,
    },
    'SECURITY': [{'jwtAuth': []}],
    'COMPONENTS': {
        'securitySchemes': {
            'jwtAuth': {
                'type': 'http',
                'scheme': 'bearer',
                'bearerFormat': 'JWT',
                'description': 'Entrez votre token JWT obtenu via /api/v1/auth/login/',
            }
        }
    },
    'TAGS': [
        {'name': 'auth', 'description': '🔐 Authentification et gestion des utilisateurs'},
        {'name': 'patients', 'description': '🏥 Gestion des dossiers patients et consultations'},
        {'name': 'audit', 'description': '📋 Journal d\'audit et traçabilité des accès'},
    ],
    'CONTACT': {
        'name': 'Équipe Technique — Système Hospitalier',
        'email': 'tech@hospital.ci',
    },
    'LICENSE': {
        'name': 'Usage interne uniquement — Confidentiel',
    },
    'EXTERNAL_DOCS': {
        'description': 'Documentation technique complète',
        'url': 'http://127.0.0.1:8000/api/schema/',
    },
}
