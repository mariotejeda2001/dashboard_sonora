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
        return

    # print(f"📥 Recibido: {topic} -> {payload}") # Descomentar para debug

    try:
        parts = topic.split('/')
        if len(parts) == 3:
            municipio = parts[1]
            variable = parts[2]

            # ### NUEVO: DETECTAR ALERTAS (Texto) ###
            if variable == 'alerta':
                # Creamos un objeto de alerta con hora
                import datetime
                hora = datetime.datetime.now().strftime("%H:%M:%S")
                nueva_alerta = {
                    "municipio": municipio,
                    "mensaje": payload,
                    "hora": hora
                }

                # Recuperamos la lista actual de alertas del caché
                alertas = cache.get('alertas_recientes', [])

                # Agregamos la nueva al principio
                alertas.insert(0, nueva_alerta)

                # Solo guardamos las últimas 5 para no llenar la pantalla
                alertas = alertas[:5]

                # Guardamos de nuevo en caché
                cache.set('alertas_recientes', alertas, timeout=None)
                print(f"⚠️ ALERTA GUARDADA: {payload}")
                return  # Terminamos aquí, no intentamos guardar en BD numérica

            # --- AQUI SIGUE LA LÓGICA NORMAL DE NÚMEROS ---

            # 1. Guardar dato actual en Caché
            cache_key = f"dato_{municipio}_{variable}"
            cache.set(cache_key, payload, timeout=None)

            # Actualizar lista de municipios
            lista = cache.get('lista_municipios', [])
            if municipio not in lista:
                lista.append(municipio)
                cache.set('lista_municipios', lista)

            # 2. Guardar en BD (Solo si es número)
            valor_float = float(payload)
            DatoClimatico.objects.create(
                municipio=municipio,
                variable=variable,
                valor=valor_float
            )

    except ValueError:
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