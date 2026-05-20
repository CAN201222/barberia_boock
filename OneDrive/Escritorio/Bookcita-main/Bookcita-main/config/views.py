from django.http import JsonResponse


def api_root(request):
    return JsonResponse(
        {
            'name': 'Backend Barberia API',
            'status': 'ok',
            'docs': '/api/docs/',
            'schema': '/api/schema/',
            'health': '/health/',
            'endpoints': {
                'auth': '/api/auth/',
                'services': '/api/services/',
                'appointments': '/api/appointments/',
                'reports': '/api/reports/',
                'admin': '/admin/',
            },
        }
    )


def health_check(request):
    return JsonResponse({'status': 'healthy'})