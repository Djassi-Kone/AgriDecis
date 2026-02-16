"""Helper pour enregistrer les actions dans l'historique (évite imports circulaires)."""
from .models import Historique


def creer_entree_historique(email, type_utilisateur, action, details=""):
    type_map = {
        'ADMIN': Historique.TypeUtilisateur.ADMIN,
        'AGRICULTEUR': Historique.TypeUtilisateur.AGRICULTEUR,
        'AGRONOME': Historique.TypeUtilisateur.AGRONOME,
    }
    Historique.objects.create(
        emailUtilisateur=email,
        typeUtilisateur=type_map.get(type_utilisateur, Historique.TypeUtilisateur.AGRICULTEUR),
        action=action,
        details=details,
    )
