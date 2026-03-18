import logging
from rest_framework import status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.throttling import AnonRateThrottle
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.exceptions import TokenError
from .serializers import LoginSerializer, UserRegistrationSerializer, UserProfileSerializer
from apps.audit.services import AuditService

security_logger = logging.getLogger('security')

class LoginThrottle(AnonRateThrottle):
    rate = '5/minute'

class LoginView(APIView):
    permission_classes = [AllowAny]
    throttle_classes   = [LoginThrottle]

    def post(self, request):
        serializer = LoginSerializer(data=request.data, context={'request': request})
        if not serializer.is_valid():
            ip = request.META.get('REMOTE_ADDR', 'unknown')
            security_logger.warning(f"Échec login — {request.data.get('email','N/A')} — IP:{ip}")
            return Response(serializer.errors, status=status.HTTP_401_UNAUTHORIZED)
        user = serializer.validated_data['user']
        refresh = RefreshToken.for_user(user)
        refresh['role']      = user.role
        refresh['full_name'] = user.get_full_name()
        AuditService.log_action(user=user, action='LOGIN', resource='authentication', request=request)
        return Response({
            'access':  str(refresh.access_token),
            'refresh': str(refresh),
            'user': {'id': user.id, 'email': user.email, 'full_name': user.get_full_name(), 'role': user.role},
        }, status=status.HTTP_200_OK)

class LogoutView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        try:
            refresh_token = request.data.get('refresh')
            if not refresh_token:
                return Response({'error': 'Token de rafraîchissement requis.'}, status=status.HTTP_400_BAD_REQUEST)
            token = RefreshToken(refresh_token)
            token.blacklist()
            AuditService.log_action(user=request.user, action='LOGOUT', resource='authentication', request=request)
            return Response({'message': 'Déconnexion réussie.'})
        except TokenError as e:
            return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)

class RegisterView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = UserRegistrationSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        user = serializer.save()
        AuditService.log_action(user=user, action='USER_CREATED', resource='authentication', request=request)
        return Response({'message': 'Compte créé.', 'user_id': user.id}, status=status.HTTP_201_CREATED)

class ProfileView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response(UserProfileSerializer(request.user).data)
