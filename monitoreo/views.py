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
    """
    API que devuelve los datos actuales en formato JSON.
    El frontend llamará a esta función cada 3 segundos via AJAX.
    """
    # Recuperamos la lista de municipios que hemos descubierto
    # (Esta lista se crea dinámicamente en el mqtt_client.py)
    municipios = cache.get('lista_municipios', [])

    response_data = {}

    for municipio in municipios:
        # Buscamos las variables comunes en el caché para cada municipio
        # Las claves deben coincidir con cómo las guardamos en mqtt_client.py
        # f"dato_{municipio}_{variable}"
        temp = cache.get(f"dato_{municipio}_temperatura", "--")
        humedad = cache.get(f"dato_{municipio}_humedad", "--")

        # Construimos el objeto para este municipio
        response_data[municipio] = {
            'temperatura': temp,
            'humedad': humedad
        }

    # Retornamos JSON (Equivalente a return Ok(data);)
    return JsonResponse(response_data)