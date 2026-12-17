"""
URL configuration for config project.
"""

from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("accounts/", include("django.contrib.auth.urls")),
    path("", include("employees.urls")),
    path("api/v1/", include("employees.api.urls")),
    # Регистрация, вход, выход и профиль пользователя (Djoser)
    path("api/v1/auth/", include("djoser.urls")),
    # Получение и обновление JWT-токенов (Simple JWT)
    path("api/v1/auth/", include("djoser.urls.jwt")),
]

# Раздача медиафайлов в dev-режиме (DEBUG=True).
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
