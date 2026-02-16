from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.parsers import MultiPartParser, FormParser
from django.shortcuts import get_object_or_404
from django.utils import timezone
from users.permissions import IsAuthenticatedUser, IsAgriculteur
from users.historique_utils import creer_entree_historique
from users.models import Agriculteur
from .models import MoteurIA, Diagnostic, ResultatDiagnostic
from .services import run_yolo_inference, ollama_chat


@api_view(['POST'])
@permission_classes([IsAuthenticatedUser, IsAgriculteur])
def diagnostic_image(request):
    """
    Upload d'une image (caméra ou galerie) pour diagnostic YOLO.
    Enregistre Diagnostic + ResultatDiagnostic et retourne le résultat.
    """
    parser_classes = (MultiPartParser, FormParser)
    image = request.FILES.get('image')
    if not image:
        return Response(
            {'success': False, 'errors': {'image': ['Fichier image requis.']}},
            status=status.HTTP_400_BAD_REQUEST
        )
    agriculteur = request.user.instance
    moteur, _ = MoteurIA.objects.get_or_create(
        typeModel=MoteurIA.TypeMoteur.YOLO,
        defaults={'versionModel': '1.0', 'miseAJour': timezone.now()}
    )
    diag = Diagnostic.objects.create(agriculteur=agriculteur, moteurIA=moteur, image=image)
    try:
        path = diag.image.path
    except Exception:
        path = None
    out = run_yolo_inference(path)
    res = ResultatDiagnostic.objects.create(
        diagnostic=diag,
        resume=out.get('resume', ''),
        details=out.get('details'),
        scoreConfiance=out.get('scoreConfiance'),
    )
    creer_entree_historique(request.user.email, 'AGRICULTEUR', 'NOUVEAU_DIAGNOSTIC', f'Diagnostic #{diag.id}')
    return Response({
        'success': True,
        'diagnostic_id': diag.id,
        'resultat': {
            'resume': res.resume,
            'scoreConfiance': res.scoreConfiance,
            'dateResultat': res.dateResultat.isoformat(),
        },
    }, status=status.HTTP_201_CREATED)


@api_view(['GET'])
@permission_classes([IsAuthenticatedUser, IsAgriculteur])
def mes_diagnostics(request):
    """Liste des diagnostics de l'agriculteur connecté (avec résultats)."""
    agriculteur = request.user.instance
    qs = Diagnostic.objects.filter(agriculteur=agriculteur).select_related('moteurIA').order_by('-dateDemande')
    try:
        page = max(1, int(request.query_params.get('page', 1)))
    except ValueError:
        page = 1
    page_size = min(50, max(10, int(request.query_params.get('page_size', 20))))
    start = (page - 1) * page_size
    items = qs[start:start + page_size]
    resultats = []
    for d in items:
        r = getattr(d, 'resultat', None)
        resultats.append({
            'id': d.id,
            'dateDemande': d.dateDemande.isoformat(),
            'image_url': d.image.url if d.image else None,
            'resume': r.resume if r else None,
            'scoreConfiance': r.scoreConfiance if r else None,
            'dateResultat': r.dateResultat.isoformat() if r else None,
        })
    return Response({
        'success': True,
        'diagnostics': resultats,
        'page': page,
        'page_size': page_size,
        'total': qs.count(),
    }, status=status.HTTP_200_OK)


@api_view(['GET'])
@permission_classes([IsAuthenticatedUser, IsAgriculteur])
def detail_diagnostic(request, pk):
    """Détail d'un diagnostic (avec résultat) pour l'agriculteur propriétaire."""
    agriculteur = request.user.instance
    diag = get_object_or_404(Diagnostic, pk=pk, agriculteur=agriculteur)
    r = getattr(diag, 'resultat', None)
    return Response({
        'success': True,
        'diagnostic': {
            'id': diag.id,
            'dateDemande': diag.dateDemande.isoformat(),
            'image_url': diag.image.url if diag.image else None,
            'moteur': diag.moteurIA.typeModel,
            'resume': r.resume if r else None,
            'details': r.details if r else None,
            'scoreConfiance': r.scoreConfiance if r else None,
            'dateResultat': r.dateResultat.isoformat() if r else None,
        },
    }, status=status.HTTP_200_OK)


@api_view(['POST'])
@permission_classes([IsAuthenticatedUser])
def chat_conseils(request):
    """
    Chat avec Ollama pour conseils agricoles.
    Body: { "message": "...", "historique": [{ "role": "user"|"assistant", "content": "..." }] }
    Contexte (culture, localisation) pris du profil si agriculteur.
    """
    message = (request.data.get('message') or '').strip()
    if not message:
        return Response(
            {'success': False, 'errors': {'message': ['Requis.']}},
            status=status.HTTP_400_BAD_REQUEST
        )
    historique = request.data.get('historique') or []
    contexte = {}
    if hasattr(request.user, 'instance'):
        inst = request.user.instance
        if hasattr(inst, 'localisation') and inst.localisation:
            contexte['localisation'] = inst.localisation
        if hasattr(inst, 'typeCulture') and inst.typeCulture:
            contexte['type_culture'] = inst.typeCulture
        if hasattr(inst, 'specialite'):
            contexte['specialite'] = getattr(inst, 'specialite', '')
    reponse = ollama_chat(message, historique=historique, contexte=contexte)
    creer_entree_historique(request.user.email, request.user.role, 'CHAT_CONSEILS', 'Message envoyé')
    return Response({
        'success': True,
        'reponse': reponse,
    }, status=status.HTTP_200_OK)
