from django.db import models
from django.utils import timezone


class SeuilAlerteMeteo(models.Model):
    """
    Seuils d'alerte météo configurables par l'admin.
    Dépassement = envoi d'une notification aux agriculteurs concernés.
    """
    libelle = models.CharField(max_length=100)
    # Type: temperature_min, temperature_max, vent_kmh, pluie_mm, etc.
    typeSeuil = models.CharField(max_length=50)
    valeurSeuil = models.FloatField()
    unite = models.CharField(max_length=20, blank=True)  # °C, km/h, mm, etc.
    actif = models.BooleanField(default=True)
    dateModification = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['typeSeuil']
        verbose_name_plural = 'Seuils alerte météo'

    def __str__(self):
        return f"{self.libelle} ({self.typeSeuil}): {self.valeurSeuil} {self.unite}"


class ParametresNotification(models.Model):
    """
    Paramètres des notifications (alertes météo, etc.) modifiables par l'admin.
    """
    cle = models.CharField(max_length=100, unique=True)
    valeur = models.TextField(blank=True)
    description = models.CharField(max_length=255, blank=True)
    dateModification = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.cle}: {self.valeur[:50] if self.valeur else ''}"
