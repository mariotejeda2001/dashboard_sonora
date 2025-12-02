from django.contrib import admin
from django.urls import path, include # Importante: agregar 'include'

urlpatterns = [
    path('admin/', admin.site.urls),
    # Esto redirige la ruta raíz '' directamente a tu app de monitoreo
    path('', include('monitoreo.urls')),
]