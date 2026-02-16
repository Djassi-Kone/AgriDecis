from django.db import models
from django.utils import timezone
from django.utils.crypto import get_random_string
from datetime import timedelta


class Utilisateur(models.Model):
    """
    Classe mère pour tous les types d'utilisateurs (admin, agriculteur, agronome).
    """

    nom = models.CharField(max_length=50)
    prenom = models.CharField(max_length=50)
    email = models.EmailField(unique=True)
    motDePasse = models.CharField(max_length=128)  # mot de passe hashé
    # téléphone facultatif mais unique s'il est renseigné
    telephone = models.CharField(max_length=20, unique=True, blank=True, null=True)
    actif = models.BooleanField(default=True)
    dateCreation = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return f"{self.nom} {self.prenom}"

    class Meta:
        abstract = True  # cette classe n'a pas sa propre table

    # Méthodes génériques
    def seConnecter(self):
        return f"{self.nom} {self.prenom} connecté(e)"

    def seDeconnecter(self):
        return f"{self.nom} {self.prenom} déconnecté(e)"

    def modifierProfil(self, nom=None, prenom=None, email=None, telephone=None):
        if nom:
            self.nom = nom
        if prenom:
            self.prenom = prenom
        if email:
            self.email = email
        if telephone:
            self.telephone = telephone
        self.save()


class Administrateur(Utilisateur):
    """
    Admin fonctionnel du système (ne gère pas l'auth Django ici, mais la logique métier).
    """

    # Gestion des comptes
    def modifierCompte(self, utilisateur, **kwargs):
        """Modifie les informations de profil d'un utilisateur."""
        utilisateur.modifierProfil(**kwargs)
        return utilisateur

    def afficherProfil(self):
        return f"Admin: {self.nom} {self.prenom}"

    def supprimerCompte(self, utilisateur):
        """Supprime un utilisateur (en pratique, on vérifiera qu'il reste au moins un admin)."""
        utilisateur.delete()

    def activerCompte(self, utilisateur):
        utilisateur.actif = True
        utilisateur.save()

    def desactiverCompte(self, utilisateur):
        utilisateur.actif = False
        utilisateur.save()


class Agriculteur(Utilisateur):
    localisation = models.CharField(max_length=100, blank=True)
    typeCulture = models.CharField(max_length=100, blank=True)

    # Ici on garde les méthodes métier simples, la vraie logique passera plutôt par des services/vues.


class Agronome(Utilisateur):
    specialite = models.CharField(max_length=100, blank=True)


class Historique(models.Model):
    """
    Historique des actions d'un utilisateur dans le système.
    Chaque entrée correspond à une action (consultation, like, diagnostic, etc.).
    """

    class TypeUtilisateur(models.TextChoices):
        ADMIN = "ADMIN", "Administrateur"
        AGRICULTEUR = "AGRICULTEUR", "Agriculteur"
        AGRONOME = "AGRONOME", "Agronome"

    emailUtilisateur = models.EmailField()
    typeUtilisateur = models.CharField(
        max_length=20, choices=TypeUtilisateur.choices
    )
    action = models.CharField(max_length=200)  # ex : "CONSULTATION_CONTENU", "NOUVEAU_DIAGNOSTIC"
    details = models.TextField(blank=True)  # message compréhensible pour l'utilisateur
    dateAction = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return f"[{self.dateAction}] {self.typeUtilisateur} {self.emailUtilisateur} - {self.action}"


class TokenReinitialisation(models.Model):
    """
    Token pour la réinitialisation de mot de passe.
    Expirable et à usage unique.
    """

    email = models.EmailField()
    token = models.CharField(max_length=64, unique=True)
    dateCreation = models.DateTimeField(default=timezone.now)
    utilise = models.BooleanField(default=False)
    # Durée de validité : 2 minutes par défaut
    dureeValidite = models.DurationField(default=timedelta(minutes=2))

    class Meta:
        ordering = ["-dateCreation"]

    def __str__(self):
        return f"Token pour {self.email} - {'Utilisé' if self.utilise else 'Valide'}"

    @classmethod
    def generer_token(cls, email):
        """Génère un nouveau token pour un email."""
        token = get_random_string(length=64)
        return cls.objects.create(email=email, token=token)

    def est_valide(self):
        """Vérifie si le token est encore valide (non utilisé et non expiré)."""
        if self.utilise:
            return False
        expiration = self.dateCreation + self.dureeValidite
        return timezone.now() < expiration

    def marquer_utilise(self):
        """Marque le token comme utilisé."""
        self.utilise = True
        self.save()
