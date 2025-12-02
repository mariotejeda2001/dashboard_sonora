from django.contrib import admin
from .models import DatoClimatico

@admin.register(DatoClimatico)
class DatoAdmin(admin.ModelAdmin):
    list_display = ('fecha', 'municipio', 'variable', 'valor')
    list_filter = ('municipio', 'variable') # Filtros laterales
    search_fields = ('municipio',)