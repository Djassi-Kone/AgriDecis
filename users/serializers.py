from rest_framework import serializers
from django.contrib.auth.hashers import make_password, check_password
from django.db import models
from .models import Administrateur, Agriculteur, Agronome, TokenReinitialisation


class LoginSerializer(serializers.Serializer):
    """Serializer pour la connexion (email ou téléphone + mot de passe)."""
    identifiant = serializers.CharField()  # email ou téléphone
    motDePasse = serializers.CharField(write_only=True)
    typeUtilisateur = serializers.CharField(required=False)  # pour distinguer admin/agriculteur/agronome

    def validate(self, data):
        identifiant = data.get('identifiant')
        mot_de_passe = data.get('motDePasse')
        type_utilisateur = data.get('typeUtilisateur', '').upper()

        # Admin : uniquement email
        if type_utilisateur == 'ADMIN':
            try:
                utilisateur = Administrateur.objects.get(email=identifiant)
            except Administrateur.DoesNotExist:
                raise serializers.ValidationError("Email ou mot de passe incorrect.")
        # Agriculteur ou Agronome : email ou téléphone
        elif type_utilisateur == 'AGRICULTEUR':
            try:
                utilisateur = Agriculteur.objects.get(
                    models.Q(email=identifiant) | models.Q(telephone=identifiant)
                )
            except Agriculteur.DoesNotExist:
                raise serializers.ValidationError("Identifiant ou mot de passe incorrect.")
        elif type_utilisateur == 'AGRONOME':
            try:
                utilisateur = Agronome.objects.get(
                    models.Q(email=identifiant) | models.Q(telephone=identifiant)
                )
            except Agronome.DoesNotExist:
                raise serializers.ValidationError("Identifiant ou mot de passe incorrect.")
        else:
            raise serializers.ValidationError("Type d'utilisateur invalide.")

        # Vérifier le mot de passe
        if not check_password(mot_de_passe, utilisateur.motDePasse):
            raise serializers.ValidationError("Identifiant ou mot de passe incorrect.")

        # Vérifier si le compte est actif
        if not utilisateur.actif:
            raise serializers.ValidationError("Votre compte est désactivé.")

        data['utilisateur'] = utilisateur
        return data


class InscriptionSerializer(serializers.Serializer):
    """Serializer pour l'inscription (agriculteur ou agronome uniquement)."""
    nom = serializers.CharField(max_length=50)
    prenom = serializers.CharField(max_length=50)
    email = serializers.EmailField()
    telephone = serializers.CharField(max_length=20, required=False, allow_blank=True)
    motDePasse = serializers.CharField(write_only=True, min_length=6)
    typeUtilisateur = serializers.ChoiceField(choices=['AGRICULTEUR', 'AGRONOME'])
    # Champs spécifiques
    localisation = serializers.CharField(max_length=100, required=False, allow_blank=True)
    typeCulture = serializers.CharField(max_length=100, required=False, allow_blank=True)
    specialite = serializers.CharField(max_length=100, required=False, allow_blank=True)

    def validate_email(self, value):
        # Vérifier que l'email n'existe pas déjà
        if Agriculteur.objects.filter(email=value).exists() or \
           Agronome.objects.filter(email=value).exists() or \
           Administrateur.objects.filter(email=value).exists():
            raise serializers.ValidationError("Cet email est déjà utilisé.")
        return value

    def validate_telephone(self, value):
        if value:
            # Vérifier que le téléphone n'existe pas déjà
            if Agriculteur.objects.filter(telephone=value).exists() or \
               Agronome.objects.filter(telephone=value).exists() or \
               Administrateur.objects.filter(telephone=value).exists():
                raise serializers.ValidationError("Ce numéro de téléphone est déjà utilisé.")
        return value

    def create(self, validated_data):
        type_utilisateur = validated_data.pop('typeUtilisateur')
        mot_de_passe = validated_data.pop('motDePasse')
        validated_data['motDePasse'] = make_password(mot_de_passe)

        if type_utilisateur == 'AGRICULTEUR':
            return Agriculteur.objects.create(**validated_data)
        else:  # AGRONOME
            return Agronome.objects.create(**validated_data)


class DemandeReinitialisationSerializer(serializers.Serializer):
    """Serializer pour demander une réinitialisation de mot de passe."""
    email = serializers.EmailField()

    def validate_email(self, value):
        # Vérifier que l'email existe (peut être admin, agriculteur ou agronome)
        if not (Administrateur.objects.filter(email=value).exists() or
                Agriculteur.objects.filter(email=value).exists() or
                Agronome.objects.filter(email=value).exists()):
            # On ne révèle pas si l'email existe ou non (sécurité)
            pass  # On génère quand même un token pour éviter l'énumération d'emails
        return value


class ConfirmationReinitialisationSerializer(serializers.Serializer):
    """Serializer pour confirmer la réinitialisation avec le token."""
    token = serializers.CharField()
    nouveauMotDePasse = serializers.CharField(write_only=True, min_length=6)

    def validate_token(self, value):
        try:
            token_obj = TokenReinitialisation.objects.get(token=value)
            if not token_obj.est_valide():
                raise serializers.ValidationError("Ce lien a expiré ou a déjà été utilisé.")
            return value
        except TokenReinitialisation.DoesNotExist:
            raise serializers.ValidationError("Token invalide.")

    def save(self):
        token = self.validated_data['token']
        nouveau_mot_de_passe = self.validated_data['nouveauMotDePasse']
        
        token_obj = TokenReinitialisation.objects.get(token=token)
        email = token_obj.email
        
        # Trouver l'utilisateur (peut être admin, agriculteur ou agronome)
        utilisateur = None
        if Administrateur.objects.filter(email=email).exists():
            utilisateur = Administrateur.objects.get(email=email)
        elif Agriculteur.objects.filter(email=email).exists():
            utilisateur = Agriculteur.objects.get(email=email)
        elif Agronome.objects.filter(email=email).exists():
            utilisateur = Agronome.objects.get(email=email)
        
        if utilisateur:
            utilisateur.motDePasse = make_password(nouveau_mot_de_passe)
            utilisateur.save()
            token_obj.marquer_utilise()
        
        return utilisateur
