from django.db import models
from django.utils import timezone


class MoteurIA(models.Model):
    """
    Moteur IA utilisé par le système : YOLO pour les images
    """

    class TypeMoteur(models.TextChoices):
        YOLO = "YOLO", "YOLO (diagnostic image)"
        AUTRE = "AUTRE", "Autre"

    typeModel = models.CharField(
        max_length=50, choices=TypeMoteur.choices, default=TypeMoteur.YOLO
    )
    versionModel = models.CharField(max_length=50)
    miseAJour = models.DateTimeField(default=timezone.now)

    def __str__(self) -> str:
        return f"{self.typeModel} v{self.versionModel}"


class Diagnostic(models.Model):
    """
    Diagnostic retourné par le moteur IA à partir d'une image envoyée par l'agriculteur.
    """

    agriculteur = models.ForeignKey(
        "users.Agriculteur",
        on_delete=models.CASCADE,
        related_name="diagnostics",
    )
    moteurIA = models.ForeignKey(
        MoteurIA,
        on_delete=models.CASCADE,
        related_name="diagnostics",
    )
    # Image envoyée (photo prise avec la caméra ou choisie dans la galerie)
    image = models.ImageField(upload_to="diagnostics/", null=True, blank=True)
    dateDemande = models.DateTimeField(default=timezone.now)


class ResultatDiagnostic(models.Model):
    """
    Résultat associé à un diagnostic : texte explicatif, score de confiance, etc.
    Permet à l'utilisateur de revoir l'historique de ses diagnostics.
    """

    diagnostic = models.OneToOneField(
        Diagnostic,
        on_delete=models.CASCADE,
        related_name="resultat",
    )
    resume = models.TextField()  # ex : maladie détectée, synthèse du diagnostic
    details = models.JSONField(null=True, blank=True)  # pour stocker les sorties brutes de YOLO
    scoreConfiance = models.FloatField(null=True, blank=True)
    dateResultat = models.DateTimeField(default=timezone.now)
