from django.contrib import admin
from .models import MoteurIA

@admin.register(MoteurIA)
class MoteurIAAdmin(admin.ModelAdmin):
    list_display = ('id', 'typeModel', 'versionModel', 'miseAJour')
    search_fields = ('typeModel', 'versionModel')
    list_filter = ('typeModel', 'versionModel', 'miseAJour')
