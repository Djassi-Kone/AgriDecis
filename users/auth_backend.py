"""
Authentification JWT pour AgriDecis.
Stocke dans le token : role (ADMIN, AGRICULTEUR, AGRONOME) + user_id.
Permet de retrouver l'instance métier (Administrateur, Agriculteur, Agronome) à partir du JWT.
"""
import jwt
from datetime import datetime, timedelta
from django.conf import settings
from rest_framework import authentication, exceptions
from .models import Administrateur, Agriculteur, Agronome


# Clé pour signer les tokens (utiliser SECRET_KEY du projet ou une clé dédiée)
def _get_jwt_secret():
    return getattr(settings, 'JWT_SECRET_KEY', settings.SECRET_KEY)


def _get_jwt_algorithm():
    return getattr(settings, 'JWT_ALGORITHM', 'HS256')


def _get_access_token_lifetime():
    return getattr(settings, 'JWT_ACCESS_TOKEN_LIFETIME', timedelta(hours=1))


def _get_refresh_token_lifetime():
    return getattr(settings, 'JWT_REFRESH_TOKEN_LIFETIME', timedelta(days=7))


class UtilisateurAuth:
    """
    Objet attaché à request.user après authentification JWT.
    Donne accès à l'instance métier (Administrateur, Agriculteur, Agronome) sans exposer le mot de passe.
    """
    def __init__(self, instance):
        self._instance = instance
        self.id = instance.id
        self.email = instance.email
        self.nom = instance.nom
        self.prenom = instance.prenom
        self.telephone = instance.telephone
        self.actif = instance.actif
        if isinstance(instance, Administrateur):
            self.role = 'ADMIN'
        elif isinstance(instance, Agriculteur):
            self.role = 'AGRICULTEUR'
            self.localisation = getattr(instance, 'localisation', '')
            self.typeCulture = getattr(instance, 'typeCulture', '')
        else:
            self.role = 'AGRONOME'
            self.specialite = getattr(instance, 'specialite', '')

    @property
    def instance(self):
        """Instance du modèle (Administrateur, Agriculteur, Agronome) pour les vues qui en ont besoin."""
        return self._instance

    def __str__(self):
        return f"{self.role}:{self.email}"


def get_user_from_role_id(role, user_id):
    """Retourne l'instance métier correspondant à (role, user_id) ou None."""
    role = (role or '').upper()
    if role == 'ADMIN':
        try:
            return Administrateur.objects.get(pk=user_id)
        except Administrateur.DoesNotExist:
            return None
    if role == 'AGRICULTEUR':
        try:
            return Agriculteur.objects.get(pk=user_id)
        except Agriculteur.DoesNotExist:
            return None
    if role == 'AGRONOME':
        try:
            return Agronome.objects.get(pk=user_id)
        except Agronome.DoesNotExist:
            return None
    return None


def create_tokens_for_user(instance):
    """
    Crée access_token et refresh_token pour un utilisateur (Administrateur, Agriculteur, Agronome).
    Retourne dict: access, refresh, access_expires, refresh_expires.
    """
    if isinstance(instance, Administrateur):
        role = 'ADMIN'
    elif isinstance(instance, Agriculteur):
        role = 'AGRICULTEUR'
    else:
        role = 'AGRONOME'
    payload_base = {'role': role, 'user_id': instance.id, 'email': instance.email}
    now = datetime.utcnow()
    access_exp = now + _get_access_token_lifetime()
    refresh_exp = now + _get_refresh_token_lifetime()
    access_payload = {**payload_base, 'exp': access_exp, 'iat': now, 'type': 'access'}
    refresh_payload = {**payload_base, 'exp': refresh_exp, 'iat': now, 'type': 'refresh'}
    secret = _get_jwt_secret()
    algo = _get_jwt_algorithm()
    access = jwt.encode(access_payload, secret, algorithm=algo)
    refresh = jwt.encode(refresh_payload, secret, algorithm=algo)
    if isinstance(access, bytes):
        access = access.decode('utf-8')
    if isinstance(refresh, bytes):
        refresh = refresh.decode('utf-8')
    return {
        'access': access,
        'refresh': refresh,
        'access_expires': access_exp.isoformat() + 'Z',
        'refresh_expires': refresh_exp.isoformat() + 'Z',
    }


class JWTAuthentication(authentication.BaseAuthentication):
    """
    Authentification par JWT (Bearer token).
    Décode le token, récupère role + user_id, charge l'instance et retourne (UtilisateurAuth(instance), token).
    """
    keyword = 'Bearer'

    def authenticate(self, request):
        auth_header = authentication.get_authorization_header(request)
        if not auth_header:
            return None
        parts = auth_header.decode('utf-8').split()
        if len(parts) != 2 or parts[0] != self.keyword:
            return None
        token = parts[1]
        try:
            payload = jwt.decode(
                token,
                _get_jwt_secret(),
                algorithms=[_get_jwt_algorithm()],
            )
        except jwt.ExpiredSignatureError:
            raise exceptions.AuthenticationFailed('Token expiré.')
        except jwt.InvalidTokenError:
            raise exceptions.AuthenticationFailed('Token invalide.')
        if payload.get('type') != 'access':
            raise exceptions.AuthenticationFailed('Type de token invalide.')
        role = payload.get('role')
        user_id = payload.get('user_id')
        if not role or not user_id:
            raise exceptions.AuthenticationFailed('Token invalide.')
        user_instance = get_user_from_role_id(role, user_id)
        if user_instance is None:
            raise exceptions.AuthenticationFailed('Utilisateur introuvable.')
        if not getattr(user_instance, 'actif', True):
            raise exceptions.AuthenticationFailed('Compte désactivé.')
        return (UtilisateurAuth(user_instance), token)
