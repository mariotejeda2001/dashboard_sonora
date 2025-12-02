from django.db import models

class DatoClimatico(models.Model):
    municipio = models.CharField(max_length=100)
    variable = models.CharField(max_length=50) # Ej: temperatura, humedad
    valor = models.FloatField()
    fecha = models.DateTimeField(auto_now_add=True) # Se guarda la hora autom.

    def __str__(self):
        return f"{self.fecha.strftime('%H:%M:%S')} - {self.municipio}: {self.variable} = {self.valor}"

    class Meta:
        ordering = ['-fecha'] # Lo más nuevo primero