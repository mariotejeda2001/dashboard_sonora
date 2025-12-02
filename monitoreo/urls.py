from django.urls import path
from . import views

urlpatterns = [
    # Esta ruta apunta a la vista 'dashboard' que crearemos en el siguiente paso
    path('', views.dashboard, name='dashboard'),

    # Ruta para la API de datos (la usaremos para actualizar las gráficas con JS)
    path('api/datos/', views.get_datos, name='get_datos'),
]