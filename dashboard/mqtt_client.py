import paho.mqtt.client as mqtt
from django.core.cache import cache
import random
from monitoreo.models import DatoClimatico #importacion de la base de datos

# --- CONFIGURACIÓN ---
BROKER = 'broker.emqx.io'
PORT = 1883
TOPIC = "sonora/#"
CLIENT_ID = f"python-mqtt-sonora-{random.randint(1000, 9999)}"


def on_connect(client, userdata, flags, rc):
    if rc == 0:
        print(f"✅ Conectado al Broker MQTT. Suscrito a: {TOPIC}")
        client.subscribe(TOPIC)
    else:
        print(f"❌ Error de conexión, código: {rc}")


def on_message(client, userdata, msg):
    topic = msg.topic
    try:
        payload = msg.payload.decode()
    except:
        # Si llega algo raro que no sea texto, lo ignoramos
        return

    # Imprimir en consola
    print(f"📥 Recibido: {topic} -> {payload}")

    try:
        parts = topic.split('/')
        if len(parts) == 3:
            municipio = parts[1]
            variable = parts[2]

            # 1. GUARDAR EN CACHÉ (Para que se vea en vivo en la web)
            # Guardamos todo tal cual llega (sea texto o número)
            cache_key = f"dato_{municipio}_{variable}"
            cache.set(cache_key, payload, timeout=None)

            # Actualizamos lista de municipios
            lista = cache.get('lista_municipios', [])
            if municipio not in lista:
                lista.append(municipio)
                cache.set('lista_municipios', lista)

            # 2. GUARDAR EN BASE DE DATOS (Solo si es número)
            # Intentamos convertir a float. Si falla (ej: es una alerta de texto),
            # salta al 'except ValueError' y no lo guarda en la BD.
            valor_float = float(payload)

            # Si llegamos aquí, es un número válido. ¡Guardamos!
            DatoClimatico.objects.create(
                municipio=municipio,
                variable=variable,
                valor=valor_float
            )
            # print("   💾 Guardado en BD")

    except ValueError:
        # Esto pasa si llega texto (ej: "ALERTA", JSON, etc.)
        # No lo guardamos en BD porque el campo 'valor' espera un número.
        pass
    except Exception as e:
        print(f"Error procesando: {e}")


def start_mqtt():
    client = mqtt.Client(CLIENT_ID)
    client.on_connect = on_connect
    client.on_message = on_message

    try:
        client.connect(BROKER, PORT, 60)
        client.loop_start()
    except Exception as e:
        print(f"Error iniciando MQTT: {e}")