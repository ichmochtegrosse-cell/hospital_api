import re
import bleach
from django.contrib.auth import authenticate
from django.utils import timezone
from rest_framework import serializers
from rest_framework_simplejwt.tokens import RefreshToken
from .models import User

SQL_INJECTION_PATTERNS = [
    r'(\bSELECT\b|\bINSERT\b|\bUPDATE\b|\bDELETE\b|\bDROP\b|\bUNION\b|\bEXEC\b)',
    r'(--|#|/\*|\*/)',
    r"(';|;--|'--)",
]

def sanitize_input(value):
    if not isinstance(value, str):
        return value
    cleaned = bleach.clean(value, tags=[], strip=True)
    combined = '|'.join(SQL_INJECTION_PATTERNS)
    if re.search(combined, cleaned, re.IGNORECASE):
        raise serializers.ValidationError("Entrée invalide : caractères non autorisés détectés.")
    return cleaned.strip()

class UserRegistrationSerializer(serializers.ModelSerializer):
    password         = serializers.CharField(write_only=True, min_length=8)
    password_confirm = serializers.CharField(write_only=True)

    class Meta:
        model  = User
        fields = ('email', 'first_name', 'last_name', 'role', 'password', 'password_confirm')

    def validate_email(self, value):
        return sanitize_input(value.lower())

    def validate_first_name(self, value):
        return sanitize_input(value)

    def validate_last_name(self, value):
        return sanitize_input(value)

    def validate_password(self, value):
        errors = []
        if len(value) < 8:
            errors.append("Au moins 8 caractères.")
        if not re.search(r'[A-Z]', value):
            errors.append("Au moins une majuscule.")
        if not re.search(r'[0-9]', value):
            errors.append("Au moins un chiffre.")
        if not re.search(r'[!@#$%^&*(),.?":{}|<>]', value):
            errors.append("Au moins un caractère spécial.")
        if errors:
            raise serializers.ValidationError(errors)
        return value

    def validate(self, attrs):
        if attrs['password'] != attrs.pop('password_confirm'):
            raise serializers.ValidationError({"password": "Les mots de passe ne correspondent pas."})
        return attrs

    def create(self, validated_data):
        return User.objects.create_user(**validated_data)

class LoginSerializer(serializers.Serializer):
    email    = serializers.EmailField()
    password = serializers.CharField(write_only=True)

    def validate_email(self, value):
        return sanitize_input(value.lower())

    def validate(self, attrs):
        email   = attrs.get('email')
        password = attrs.get('password')
        request = self.context.get('request')
        try:
            user_obj = User.objects.get(email=email)
            if user_obj.is_locked():
                raise serializers.ValidationError("Compte verrouillé. Réessayez dans 30 minutes.")
        except User.DoesNotExist:
            raise serializers.ValidationError("Identifiants invalides.")
        user = authenticate(request=request, username=email, password=password)
        if not user:
            user_obj.increment_failed_attempts()
            raise serializers.ValidationError("Identifiants invalides.")
        if not user.is_active:
            raise serializers.ValidationError("Ce compte est désactivé.")
        user.reset_failed_attempts()
        ip = request.META.get('REMOTE_ADDR') if request else None
        User.objects.filter(pk=user.pk).update(last_login_ip=ip, last_login=timezone.now())
        attrs['user'] = user
        return attrs

class UserProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model  = User
        fields = ('id', 'email', 'first_name', 'last_name', 'role', 'date_joined', 'last_login_ip')
        read_only_fields = fields
