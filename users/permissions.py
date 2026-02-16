"""
Permissions par rôle pour protéger les endpoints API.
À utiliser avec request.user de type UtilisateurAuth (auth_backend).
"""
from rest_framework import permissions


class IsAuthenticatedUser(permissions.BasePermission):
    """Exige que request.user soit un UtilisateurAuth (authentifié via JWT)."""
    message = "Authentification requise."

    def has_permission(self, request, view):
        return bool(
            request.user
            and hasattr(request.user, 'role')
            and request.user.role in ('ADMIN', 'AGRICULTEUR', 'AGRONOME')
        )


class IsAdmin(permissions.BasePermission):
    """Réservé aux administrateurs."""
    message = "Accès réservé aux administrateurs."

    def has_permission(self, request, view):
        return bool(
            request.user
            and hasattr(request.user, 'role')
            and request.user.role == 'ADMIN'
        )


class IsAgriculteur(permissions.BasePermission):
    """Réservé aux agriculteurs."""
    message = "Accès réservé aux agriculteurs."

    def has_permission(self, request, view):
        return bool(
            request.user
            and hasattr(request.user, 'role')
            and request.user.role == 'AGRICULTEUR'
        )


class IsAgronome(permissions.BasePermission):
    """Réservé aux agronomes."""
    message = "Accès réservé aux agronomes."

    def has_permission(self, request, view):
        return bool(
            request.user
            and hasattr(request.user, 'role')
            and request.user.role == 'AGRONOME'
        )


class IsAdminOrAgronome(permissions.BasePermission):
    """Admin ou Agronome (ex: gestion des contenus)."""
    message = "Accès réservé aux administrateurs ou agronomes."

    def has_permission(self, request, view):
        return bool(
            request.user
            and hasattr(request.user, 'role')
            and request.user.role in ('ADMIN', 'AGRONOME')
        )


class IsAdminOrReadOnly(permissions.BasePermission):
    """Admin peut tout faire, les autres en lecture seule (ex: paramètres météo)."""
    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS:
            return bool(
                request.user
                and hasattr(request.user, 'role')
            )
        return bool(
            request.user
            and hasattr(request.user, 'role')
            and request.user.role == 'ADMIN'
        )
