from django.contrib import admin
from django.urls import path, include, re_path
from django.conf import settings
from django.conf.urls.static import static
from django.shortcuts import redirect

def error_404(request, exception=None):
    from django.http import JsonResponse
    return JsonResponse({'error': 'Not found'}, status=404)

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/', include('core.api_urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)

handler404 = 'informatics_site.urls.error_404'
