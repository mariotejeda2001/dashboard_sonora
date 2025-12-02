from django.db import models

class DatoClimatico(models.Model):
    """
    Modelo ORM para persistencia de datos históricos.
    Cada instancia representa una lectura válida de un sensor recibida vía MQTT.
    """
    municipio = models.CharField(max_length=100, help_text="Nombre del municipio origen")
    variable = models.CharField(max_length=50, help_text="Tipo de medición (temperatura, humedad, etc)")
    valor = models.FloatField(help_text="Valor numérico de la medición")
    fecha = models.DateTimeField(auto_now_add=True, help_text="Timestamp de recepción")

    def __str__(self):
        return f"{self.fecha.strftime('%H:%M:%S')} - {self.municipio}: {self.variable} = {self.valor}"

    class Meta:
        ordering = ['-fecha'] # Orden descendente (lo más nuevo primero)
        verbose_name = "Dato Climático"
        verbose_name_plural = "Datos Climáticos"