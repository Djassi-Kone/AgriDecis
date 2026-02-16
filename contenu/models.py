from django.db import models
from django.utils import timezone


class Contenu(models.Model):
    """
    Contenu créé par un agronome, consulté/liké/commenté/téléchargé par les agriculteurs.
    Types possibles : VIDEO, AUDIO, TEXTE.
    """

    class TypeContenu(models.TextChoices):
        VIDEO = "VIDEO", "Vidéo"
        AUDIO = "AUDIO", "Audio"
        TEXTE = "TEXTE", "Texte"

    class StatutContenu(models.TextChoices):
        BROUILLON = "BROUILLON", "Brouillon"
        PUBLIE = "PUBLIE", "Publié"
        DESACTIVE = "DESACTIVE", "Désactivé"

    titre = models.CharField(max_length=200)
    description = models.TextField()
    typeContenu = models.CharField(
        max_length=10, choices=TypeContenu.choices, default=TypeContenu.TEXTE
    )
    langue = models.CharField(max_length=10, default="FR")
    dateCreation = models.DateTimeField(default=timezone.now)
    statutContenu = models.CharField(
        max_length=20, choices=StatutContenu.choices, default=StatutContenu.BROUILLON
    )
    agronome = models.ForeignKey(
        "users.Agronome",
        on_delete=models.CASCADE,
        related_name="contenus",
    )

    def __str__(self) -> str:
        return self.titre


class Question(models.Model):
    contenuQuestion = models.TextField()
    dateQuestion = models.DateTimeField(default=timezone.now)
    statut = models.CharField(max_length=20, default="POSEE")
    agriculteur = models.ForeignKey(
        "users.Agriculteur",
        on_delete=models.CASCADE,
        related_name="questions",
    )
    contenu = models.ForeignKey(
        Contenu,
        on_delete=models.CASCADE,
        related_name="questions",
        null=True,
        blank=True,
    )


class Reponse(models.Model):
    contenuReponse = models.TextField()
    dateReponse = models.DateTimeField(default=timezone.now)
    question = models.ForeignKey(
        Question,
        on_delete=models.CASCADE,
        related_name="reponses",
    )
    agronome = models.ForeignKey(
        "users.Agronome",
        on_delete=models.CASCADE,
        related_name="reponses",
    )


class Notification(models.Model):
    """
    Notification envoyée à un agriculteur (alerte météo, nouveau contenu, conseil, etc.).
    """

    message = models.TextField()
    dateEnvoi = models.DateTimeField(default=timezone.now)
    lu = models.BooleanField(default=False)
    agriculteur = models.ForeignKey(
        "users.Agriculteur",
        on_delete=models.CASCADE,
        related_name="notifications",
    )


class ContenuConsulter(models.Model):
    """
    Trace la consultation d'un contenu par un agriculteur.
    """

    agriculteur = models.ForeignKey(
        "users.Agriculteur",
        on_delete=models.CASCADE,
        related_name="contenus_consultes",
    )
    contenu = models.ForeignKey(
        Contenu,
        on_delete=models.CASCADE,
        related_name="consultations",
    )
    dateConsultation = models.DateTimeField(default=timezone.now)

    class Meta:
        unique_together = ("agriculteur", "contenu")  # éviter les doublons


class Signalement(models.Model):
    description = models.TextField()
    dateSignalement = models.DateTimeField(auto_now_add=True)
    statut = models.CharField(max_length=50)
    agriculteur = models.ForeignKey(
        "users.Agriculteur",
        on_delete=models.CASCADE,
        related_name="signalements",
    )
    contenu = models.ForeignKey(
        Contenu,
        on_delete=models.CASCADE,
        related_name="signalements",
    )


class Like(models.Model):
    """
    Un like d'un agriculteur sur un contenu.
    """

    agriculteur = models.ForeignKey(
        "users.Agriculteur",
        on_delete=models.CASCADE,
        related_name="likes",
    )
    contenu = models.ForeignKey(
        Contenu,
        on_delete=models.CASCADE,
        related_name="likes",
    )
    dateLike = models.DateTimeField(default=timezone.now)

    class Meta:
        unique_together = ("agriculteur", "contenu")


class Commentaire(models.Model):
    """
    Commentaire laissé par un agriculteur sur un contenu.
    """

    agriculteur = models.ForeignKey(
        "users.Agriculteur",
        on_delete=models.CASCADE,
        related_name="commentaires",
    )
    contenu = models.ForeignKey(
        Contenu,
        on_delete=models.CASCADE,
        related_name="commentaires",
    )
    texte = models.TextField()
    dateCommentaire = models.DateTimeField(default=timezone.now)


class Telechargement(models.Model):
    """
    Téléchargement d'un contenu par un agriculteur.
    """

    agriculteur = models.ForeignKey(
        "users.Agriculteur",
        on_delete=models.CASCADE,
        related_name="telechargements",
    )
    contenu = models.ForeignKey(
        Contenu,
        on_delete=models.CASCADE,
        related_name="telechargements",
    )
    dateTelechargement = models.DateTimeField(default=timezone.now)