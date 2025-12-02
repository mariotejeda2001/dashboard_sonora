from django.shortcuts import render
from django.http import JsonResponse
from django.core.cache import cache

"""
Módulo de Vistas
----------------
Define las rutas de acceso y la API de datos.
Utiliza el sistema de Caché de Django para servir datos en tiempo real
sin sobrecargar la base de datos principal.
"""


def dashboard(request):
    """
    Vista principal de la aplicación.
    Renderiza la plantilla HTML base.
    """
    return render(request, 'monitoreo/dashboard.html')


def get_datos(request):
    """
    API REST para consumo AJAX.
    Retorna un objeto JSON con dos componentes principales:
    1. 'datos': El estado actual de los sensores por municipio.
    2. 'alertas': Lista de las últimas alertas meteorológicas recibidas.
    """
    # 1. Recuperar catálogo de municipios activos
    municipios = cache.get('lista_municipios', [])

    # 2. Recuperar historial de alertas recientes
    alertas = cache.get('alertas_recientes', [])

    # Estructura de respuesta
    response_data = {
        'alertas': alertas,
        'datos': {}
    }

    # 3. Iterar sobre cada municipio para construir su estado actual
    for municipio in municipios:
        # Intentamos obtener temperatura y humedad del caché.
        # Si no existen datos aún, asignamos "--" por defecto.
        temp = cache.get(f"dato_{municipio}_temperatura", "--")
        humedad = cache.get(f"dato_{municipio}_humedad", "--")

        response_data['datos'][municipio] = {
            'temperatura': temp,
            'humedad': humedad
        }

    return JsonResponse(response_data)