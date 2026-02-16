from django.contrib import admin
from .models import Rapport

@admin.register(Rapport)
class RapportAdmin(admin.ModelAdmin):
    list_display = ('id', 'typeRapport', 'dateGeneration', 'contenu', 'idUtilisateur')
    search_fields = ('typeRapport', 'contenu')
    list_filter = ('typeRapport', 'dateGeneration')
