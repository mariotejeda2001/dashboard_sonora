import paho.mqtt.client as mqtt
from django.core.cache import cache
import random
import datetime
from monitoreo.models import DatoClimatico

"""
Módulo de Cliente MQTT
----------------------
Este script maneja la conexión con el broker MQTT, la suscripción a los tópicos
y el procesamiento de los mensajes entrantes. Se ejecuta en un hilo separado
para no bloquear el servidor web principal.
"""

# Configuración del Broker y Tópicos
BROKER = 'broker.emqx.io'
PORT = 1883
TOPIC = "sonora/#"  # Wildcard '#' para escuchar todos los municipios y variables
CLIENT_ID = f"python-mqtt-sonora-{random.randint(1000, 9999)}"


def on_connect(client, userdata, flags, rc):
    """
    Callback que se ejecuta cuando el cliente recibe respuesta de conexión del broker.
    return code: 0 indica éxito.
    """
    if rc == 0:
        print(f"✅ [MQTT] Conectado exitosamente al Broker. Suscrito a: {TOPIC}")
        client.subscribe(TOPIC)
    else:
        print(f"❌ [MQTT] Fallo en la conexión. Código de error: {rc}")


def on_message(client, userdata, msg):
    """
    Callback principal. Se ejecuta CADA VEZ que llega un mensaje nuevo.
    Aquí ocurre la lógica para clasificar datos vs alertas.
    """
    topic = msg.topic
    try:
        # Decodificamos el mensaje de bytes a string
        payload = msg.payload.decode()
    except Exception:
        # Si el mensaje no es texto válido, lo descartamos para evitar errores
        return

    try:
        # Estructura esperada del tópico: sonora/municipio/variable
        parts = topic.split('/')

        # Validamos que el tópico tenga exactamente 3 partes
        if len(parts) == 3:
            municipio = parts[1]
            variable = parts[2]

            # ---------------------------------------------------------
            # CASO 1: DETECCIÓN DE ALERTAS (Texto)
            # ---------------------------------------------------------
            if variable == 'alerta':
                # Obtenemos la hora actual para el registro
                hora_actual = datetime.datetime.now().strftime("%H:%M:%S")

                # Creamos el diccionario de la alerta
                nueva_alerta = {
                    "municipio": municipio,
                    "mensaje": payload,
                    "hora": hora_actual
                }

                # Gestión de Caché para Alertas:
                # 1. Recuperamos la lista existente (o una vacía si no existe)
                alertas = cache.get('alertas_recientes', [])
                # 2. Insertamos la nueva alerta al inicio (índice 0)
                alertas.insert(0, nueva_alerta)
                # 3. Mantenemos solo las últimas 5 para no saturar la memoria
                alertas = alertas[:5]
                # 4. Guardamos la lista actualizada en memoria
                cache.set('alertas_recientes', alertas, timeout=None)

                print(f"⚠️ [ALERTA] Recibida de {municipio}: {payload}")
                return  # Terminamos la ejecución aquí, no guardamos alerta en BD numérica

            # ---------------------------------------------------------
            # CASO 2: DATOS DE SENSORES (Numéricos)
            # ---------------------------------------------------------

            # A) Guardado en Caché (Para visualización en Tiempo Real)
            # Se guarda individualmente para acceso rápido por clave única
            cache_key = f"dato_{municipio}_{variable}"
            cache.set(cache_key, payload, timeout=None)

            # Actualizamos el índice de municipios conocidos
            # Esto permite al frontend saber qué tarjetas dibujar dinámicamente
            lista_municipios = cache.get('lista_municipios', [])
            if municipio not in lista_municipios:
                lista_municipios.append(municipio)
                cache.set('lista_municipios', lista_municipios)

            # B) Guardado en Base de Datos (Para Historial Persistente)
            # Intentamos convertir el valor a flotante.
            valor_float = float(payload)

            # Usamos el ORM de Django para insertar el registro
            DatoClimatico.objects.create(
                municipio=municipio,
                variable=variable,
                valor=valor_float
            )

    except ValueError:
        # Captura errores si intentamos convertir texto a número (float)
        # Es normal si llegan datos no numéricos que no son alertas
        pass
    except Exception as e:
        print(f"❌ Error procesando mensaje MQTT: {e}")


def start_mqtt():
    """
    Inicializa y arranca el cliente MQTT en un hilo de fondo (background).
    Utiliza loop_start() para no bloquear el hilo principal de Django.
    """
    client = mqtt.Client(CLIENT_ID)
    client.on_connect = on_connect
    client.on_message = on_message

    try:
        client.connect(BROKER, PORT, 60)
        client.loop_start()  # Inicia el loop en background
    except Exception as e:
        print(f"Error fatal iniciando servicio MQTT: {e}")