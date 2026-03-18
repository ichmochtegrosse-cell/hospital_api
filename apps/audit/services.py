import logging
from django.utils import timezone

audit_logger = logging.getLogger('audit')

class AuditService:
    CRITICAL_ACTIONS = {'PATIENT_DELETE', 'PERMISSION_DENIED'}
    WARNING_ACTIONS  = {'LOGIN_FAILED', 'USER_CREATED'}

    @classmethod
    def log_action(cls, action, resource, user=None, resource_id=None,
                   details=None, request=None, status_code=None):
        from .models import AuditLog
        if action in cls.CRITICAL_ACTIONS:
            severity = AuditLog.Severity.CRITICAL
        elif action in cls.WARNING_ACTIONS:
            severity = AuditLog.Severity.WARNING
        else:
            severity = AuditLog.Severity.INFO

        ip = user_agent = http_method = endpoint = None
        if request:
            x_forwarded = request.META.get('HTTP_X_FORWARDED_FOR')
            ip          = x_forwarded.split(',')[0].strip() if x_forwarded else request.META.get('REMOTE_ADDR')
            user_agent  = request.META.get('HTTP_USER_AGENT', '')[:500]
            http_method = request.method
            endpoint    = request.path

        log = AuditLog(
            user=user, user_email=getattr(user, 'email', ''),
            user_role=getattr(user, 'role', ''), action=action,
            resource=resource, resource_id=resource_id,
            ip_address=ip, user_agent=user_agent,
            http_method=http_method, endpoint=endpoint,
            status_code=status_code, details=details or {},
            severity=severity, timestamp=timezone.now(),
        )
        log.save()
        audit_logger.info(f"[{severity}] {action} | user={getattr(user,'email','')} | resource={resource}:{resource_id} | ip={ip}")
        return log


class AuditMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        if response.status_code in (401, 403):
            user = getattr(request, 'user', None)
            if user and not user.is_authenticated:
                user = None
            AuditService.log_action(action='PERMISSION_DENIED', resource=request.path,
                                    user=user, status_code=response.status_code, request=request)
        return response
