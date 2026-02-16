from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from django.utils import timezone
from users.permissions import IsAuthenticatedUser, IsAdmin, IsAgriculteur, IsAdminOrAgronome
from users.historique_utils import creer_entree_historique
from users.models import Agriculteur
from .models import (
    Contenu, Like, Commentaire, Telechargement,
    ContenuConsulter,
)


def _serialize_contenu(c):
    return {
        'id': c.id,
        'titre': c.titre,
        'description': c.description,
        'typeContenu': c.typeContenu,
        'langue': c.langue,
        'dateCreation': c.dateCreation.isoformat(),
        'statutContenu': c.statutContenu,
        'agronome_id': c.agronome_id,
        'nb_likes': c.likes.count(),
        'nb_commentaires': c.commentaires.count(),
    }


@api_view(['GET'])
@permission_classes([IsAuthenticatedUser])
def liste_contenus(request):
    """
    Liste des contenus visibles selon le rôle :
    - Agriculteur : PUBLIE uniquement (pas BROUILLON ni DESACTIVE)
    - Agronome : les siens + PUBLIE des autres
    - Admin : tous
    """
    user = request.user
    qs = Contenu.objects.select_related('agronome').all()
    if user.role == 'AGRICULTEUR':
        qs = qs.filter(statutContenu=Contenu.StatutContenu.PUBLIE)
    elif user.role == 'AGRONOME':
        qs = qs.filter(statutContenu=Contenu.StatutContenu.PUBLIE) | qs.filter(agronome_id=user.id)
        qs = qs.distinct()
    # Admin voit tout
    type_f = request.query_params.get('type')
    if type_f:
        qs = qs.filter(typeContenu=type_f)
    qs = qs.order_by('-dateCreation')
    page = max(1, int(request.query_params.get('page', 1)))
    page_size = min(50, max(10, int(request.query_params.get('page_size', 20))))
    start = (page - 1) * page_size
    items = qs[start:start + page_size]
    return Response({
        'success': True,
        'contenus': [_serialize_contenu(c) for c in items],
        'page': page,
        'page_size': page_size,
        'total': qs.count(),
    }, status=status.HTTP_200_OK)


@api_view(['GET'])
@permission_classes([IsAuthenticatedUser])
def detail_contenu(request, pk):
    """Détail d'un contenu (si visible pour l'utilisateur)."""
    c = get_object_or_404(Contenu, pk=pk)
    if request.user.role == 'AGRICULTEUR' and c.statutContenu != Contenu.StatutContenu.PUBLIE:
        return Response({'success': False, 'message': 'Contenu non disponible.'}, status=status.HTTP_404_NOT_FOUND)
    if request.user.role == 'AGRONOME' and c.agronome_id != request.user.id and c.statutContenu != Contenu.StatutContenu.PUBLIE:
        return Response({'success': False, 'message': 'Contenu non disponible.'}, status=status.HTTP_404_NOT_FOUND)
    return Response({'success': True, 'contenu': _serialize_contenu(c)}, status=status.HTTP_200_OK)


@api_view(['POST'])
@permission_classes([IsAuthenticatedUser, IsAgriculteur])
def consulter_contenu(request, pk):
    """Enregistre la consultation d'un contenu par l'agriculteur (et trace l'historique)."""
    c = get_object_or_404(Contenu, pk=pk)
    if c.statutContenu != Contenu.StatutContenu.PUBLIE:
        return Response({'success': False, 'message': 'Contenu non disponible.'}, status=status.HTTP_404_NOT_FOUND)
    agriculteur = request.user.instance
    ContenuConsulte.objects.get_or_create(agriculteur=agriculteur, contenu=c, defaults={'dateConsultation': timezone.now()})
    creer_entree_historique(request.user.email, 'AGRICULTEUR', 'CONSULTATION_CONTENU', f'Contenu: {c.titre}')
    return Response({'success': True, 'message': 'Consultation enregistrée.'}, status=status.HTTP_200_OK)


@api_view(['POST'])
@permission_classes([IsAuthenticatedUser, IsAgriculteur])
def like_contenu(request, pk):
    """Like un contenu (idempotent)."""
    c = get_object_or_404(Contenu, pk=pk)
    if c.statutContenu != Contenu.StatutContenu.PUBLIE:
        return Response({'success': False, 'message': 'Contenu non disponible.'}, status=status.HTTP_404_NOT_FOUND)
    agriculteur = request.user.instance
    like, created = Like.objects.get_or_create(agriculteur=agriculteur, contenu=c, defaults={'dateLike': timezone.now()})
    creer_entree_historique(request.user.email, 'AGRICULTEUR', 'LIKE_CONTENU', f'Contenu: {c.titre}')
    return Response({'success': True, 'liked': True, 'message': 'Like enregistré.'}, status=status.HTTP_200_OK)


@api_view(['POST'])
@permission_classes([IsAuthenticatedUser, IsAgriculteur])
def unlike_contenu(request, pk):
    """Retire le like."""
    c = get_object_or_404(Contenu, pk=pk)
    agriculteur = request.user.instance
    Like.objects.filter(agriculteur=agriculteur, contenu=c).delete()
    return Response({'success': True, 'liked': False}, status=status.HTTP_200_OK)


@api_view(['POST'])
@permission_classes([IsAuthenticatedUser, IsAgriculteur])
def commenter_contenu(request, pk):
    """Ajoute un commentaire. Body: { "texte": "..." }"""
    c = get_object_or_404(Contenu, pk=pk)
    if c.statutContenu != Contenu.StatutContenu.PUBLIE:
        return Response({'success': False, 'message': 'Contenu non disponible.'}, status=status.HTTP_404_NOT_FOUND)
    texte = (request.data.get('texte') or '').strip()[:2000]
    if not texte:
        return Response({'success': False, 'errors': {'texte': ['Requis.']}}, status=status.HTTP_400_BAD_REQUEST)
    agriculteur = request.user.instance
    comm = Commentaire.objects.create(agriculteur=agriculteur, contenu=c, texte=texte)
    creer_entree_historique(request.user.email, 'AGRICULTEUR', 'COMMENTAIRE_CONTENU', f'Contenu: {c.titre}')
    return Response({
        'success': True,
        'commentaire': {'id': comm.id, 'texte': comm.texte, 'dateCommentaire': comm.dateCommentaire.isoformat()},
    }, status=status.HTTP_201_CREATED)


@api_view(['POST'])
@permission_classes([IsAuthenticatedUser, IsAgriculteur])
def telecharger_contenu(request, pk):
    """Enregistre un téléchargement (lien de téléchargement à gérer côté front)."""
    c = get_object_or_404(Contenu, pk=pk)
    if c.statutContenu != Contenu.StatutContenu.PUBLIE:
        return Response({'success': False, 'message': 'Contenu non disponible.'}, status=status.HTTP_404_NOT_FOUND)
    agriculteur = request.user.instance
    Telechargement.objects.create(agriculteur=agriculteur, contenu=c)
    creer_entree_historique(request.user.email, 'AGRICULTEUR', 'TELECHARGEMENT_CONTENU', f'Contenu: {c.titre}')
    return Response({'success': True, 'message': 'Téléchargement enregistré.', 'contenu': _serialize_contenu(c)}, status=status.HTTP_200_OK)


@api_view(['POST'])
@permission_classes([IsAuthenticatedUser, IsAdmin])
def desactiver_contenu(request, pk):
    """Admin : désactive un contenu (statut DESACTIVE)."""
    c = get_object_or_404(Contenu, pk=pk)
    c.statutContenu = Contenu.StatutContenu.DESACTIVE
    c.save()
    creer_entree_historique(request.user.email, 'ADMIN', 'DESACTIVATION_CONTENU', f'Contenu: {c.titre}')
    return Response({'success': True, 'message': 'Contenu désactivé.', 'contenu': _serialize_contenu(c)}, status=status.HTTP_200_OK)


@api_view(['POST'])
@permission_classes([IsAuthenticatedUser, IsAdmin])
def reactiver_contenu(request, pk):
    """Admin : réactive un contenu (statut PUBLIE)."""
    c = get_object_or_404(Contenu, pk=pk)
    c.statutContenu = Contenu.StatutContenu.PUBLIE
    c.save()
    creer_entree_historique(request.user.email, 'ADMIN', 'REACTIVATION_CONTENU', f'Contenu: {c.titre}')
    return Response({'success': True, 'message': 'Contenu réactivé.', 'contenu': _serialize_contenu(c)}, status=status.HTTP_200_OK)
