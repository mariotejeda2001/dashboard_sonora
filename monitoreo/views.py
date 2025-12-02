from django.shortcuts import render
from django.http import JsonResponse
from django.core.cache import cache


def dashboard(request):
    """
    Vista principal. Equivalente a return View(); en C#.
    Renderiza el archivo HTML inicial.
    """
    return render(request, 'monitoreo/dashboard.html')


def get_datos(request):
    municipios = cache.get('lista_municipios', [])
    # ### NUEVO: Recuperar alertas ###
    alertas = cache.get('alertas_recientes', [])

    response_data = {
        'alertas': alertas,  # Agregamos esto al paquete JSON
        'datos': {}  # Metemos los municipios aquí dentro para ordenar
    }

    for municipio in municipios:
        temp = cache.get(f"dato_{municipio}_temperatura", "--")
        humedad = cache.get(f"dato_{municipio}_humedad", "--")

        response_data['datos'][municipio] = {
            'temperatura': temp,
            'humedad': humedad
        }

    return JsonResponse(response_data)