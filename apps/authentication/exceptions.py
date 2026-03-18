import logging
from rest_framework.views import exception_handler
from rest_framework.response import Response

security_logger = logging.getLogger('security')

def custom_exception_handler(exc, context):
    response = exception_handler(exc, context)
    if response is not None:
        request = context.get('request')
        if response.status_code in (401, 403):
            user = getattr(request, 'user', None)
            security_logger.warning(
                f"Accès refusé {response.status_code} — "
                f"user={getattr(user, 'email', 'anonymous')} — "
                f"endpoint={getattr(request, 'path', 'unknown')}"
            )
        original = response.data
        if isinstance(original, dict):
            msg = " | ".join(f"{k}: {v}" for k, v in original.items())
        elif isinstance(original, list):
            msg = " | ".join(str(e) for e in original)
        else:
            msg = str(original)
        response.data = {'error': True, 'status': response.status_code, 'message': msg}
    return response
