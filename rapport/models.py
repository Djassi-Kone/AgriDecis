# dans rapport/models.py
from django.db import models
from django.utils import timezone


class Rapport(models.Model):
    typeRapport = models.CharField(max_length=100)
    dateGeneration = models.DateTimeField(auto_now_add=True)
    contenu = models.TextField()
    # Utilisateur abstrait : on stocke rôle + id pour éviter FK sur classe abstraite
    role_utilisateur = models.CharField(max_length=20)  # ADMIN, AGRICULTEUR, AGRONOME
    utilisateur_id = models.PositiveIntegerField()

    def __str__(self):
        return f"{self.typeRapport} - {self.role_utilisateur}#{self.utilisateur_id}"
