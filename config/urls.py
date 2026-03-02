from django.contrib import admin
from django.urls import path, include
from rest_framework import permissions
from drf_yasg.views import get_schema_view
from drf_yasg import openapi

schema_view = get_schema_view(
    openapi.Info(
        title="OLT Manager API",
        default_version='v1',
        description="Sistema de gestión de OLTs con arquitectura hexagonal",
        contact=openapi.Contact(email="admin@oltmanager.com"),
        license=openapi.License(name="MIT"),
    ),
    public=True,
    permission_classes=[permissions.AllowAny],
)

urlpatterns = [
    path('admin/', admin.site.urls),
    # API v1
    path('api/v1/auth/', include('apps.authentication.infrastructure.urls')),
    path('api/v1/', include('apps.olts.infrastructure.urls')),
    path('api/v1/', include('apps.traps.infrastructure.urls')),
    path('api/v1/', include('apps.alarms.infrastructure.urls')),
    # Swagger
    path('swagger/', schema_view.with_ui('swagger', cache_timeout=0), name='schema-swagger-ui'),
    path('redoc/', schema_view.with_ui('redoc', cache_timeout=0), name='schema-redoc'),
    path('swagger.json', schema_view.without_ui(cache_timeout=0), name='schema-json'),
]
