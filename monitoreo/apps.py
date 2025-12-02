from django.apps import AppConfig
import os

class MonitoreoConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'monitoreo'

    def ready(self):
        """
        Este método se ejecuta solo cuando Django ya cargó toda la base de datos.
        Aquí es seguro llamar a nuestros modelos.
        """
        # Verificamos si es el proceso principal para no iniciar el MQTT dos veces
        # (Django runserver a veces corre dos procesos: uno para detectar cambios y otro web)
        if os.environ.get('RUN_MAIN'):
            from dashboard.mqtt_client import start_mqtt
            start_mqtt()