from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from django.core.mail import send_mail
from django.conf import settings
from .models import Administrateur, Agriculteur, Agronome, TokenReinitialisation, Historique
from .serializers import (
    LoginSerializer,
    InscriptionSerializer,
    DemandeReinitialisationSerializer,
    ConfirmationReinitialisationSerializer,
)
from .auth_backend import create_tokens_for_user
from .permissions import IsAuthenticatedUser
from .historique_utils import creer_entree_historique


@api_view(['POST'])
@permission_classes([AllowAny])
def login(request):
    """
    Endpoint de connexion.
    Admin : email + mot de passe uniquement
    Agriculteur/Agronome : email OU téléphone + mot de passe
    """
    serializer = LoginSerializer(data=request.data)
    if serializer.is_valid():
        utilisateur = serializer.validated_data['utilisateur']
        type_utilisateur = serializer.validated_data.get('typeUtilisateur', '').upper()
        
        # Déterminer le type réel de l'utilisateur
        if isinstance(utilisateur, Administrateur):
            role = 'ADMIN'
            dashboard_url = '/api/admin/dashboard/'
        elif isinstance(utilisateur, Agriculteur):
            role = 'AGRICULTEUR'
            dashboard_url = '/api/agriculteur/dashboard/'
        else:  # Agronome
            role = 'AGRONOME'
            dashboard_url = '/api/agronome/dashboard/'
        
        # Créer une entrée dans l'historique
        creer_entree_historique(
            utilisateur.email,
            role,
            'CONNEXION',
            f"Connexion réussie depuis {request.META.get('REMOTE_ADDR', 'inconnu')}"
        )
        
        # Tokens JWT pour les appels API sécurisés (Flutter les envoie dans Header Authorization)
        tokens = create_tokens_for_user(utilisateur)
        
        return Response({
            'success': True,
            'message': 'Connexion réussie',
            'utilisateur': {
                'id': utilisateur.id,
                'nom': utilisateur.nom,
                'prenom': utilisateur.prenom,
                'email': utilisateur.email,
                'telephone': utilisateur.telephone or '',
                'role': role,
            },
            'dashboard_url': dashboard_url,
            'access': tokens['access'],
            'refresh': tokens['refresh'],
            'access_expires': tokens['access_expires'],
            'refresh_expires': tokens['refresh_expires'],
        }, status=status.HTTP_200_OK)
    
    return Response({
        'success': False,
        'errors': serializer.errors
    }, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
@permission_classes([AllowAny])
def inscription(request):
    """
    Endpoint d'inscription.
    Seuls AGRICULTEUR et AGRONOME peuvent s'inscrire.
    """
    serializer = InscriptionSerializer(data=request.data)
    if serializer.is_valid():
        utilisateur = serializer.save()
        
        # Créer une entrée dans l'historique
        role = 'AGRICULTEUR' if isinstance(utilisateur, Agriculteur) else 'AGRONOME'
        creer_entree_historique(
            utilisateur.email,
            role,
            'INSCRIPTION',
            f"Nouveau compte créé : {utilisateur.nom} {utilisateur.prenom}"
        )
        
        return Response({
            'success': True,
            'message': 'Inscription réussie',
            'utilisateur': {
                'id': utilisateur.id,
                'nom': utilisateur.nom,
                'prenom': utilisateur.prenom,
                'email': utilisateur.email,
                'telephone': utilisateur.telephone,
                'role': role,
            }
        }, status=status.HTTP_201_CREATED)
    
    return Response({
        'success': False,
        'errors': serializer.errors
    }, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
@permission_classes([AllowAny])
def demande_reinitialisation(request):
    """
    Endpoint pour demander une réinitialisation de mot de passe.
    Envoie un email avec un lien expirable et à usage unique.
    """
    serializer = DemandeReinitialisationSerializer(data=request.data)
    if serializer.is_valid():
        email = serializer.validated_data['email']
        
        # Vérifier que l'email existe vraiment (pour éviter l'énumération)
        if not (Administrateur.objects.filter(email=email).exists() or
                Agriculteur.objects.filter(email=email).exists() or
                Agronome.objects.filter(email=email).exists()):
            # On retourne quand même un succès pour ne pas révéler si l'email existe
            return Response({
                'success': True,
                'message': 'Si cet email existe, vous recevrez un lien de réinitialisation.'
            }, status=status.HTTP_200_OK)
        
        # Générer un token
        token_obj = TokenReinitialisation.generer_token(email)
        
        # Construire l'URL de réinitialisation (à adapter selon ton front Flutter)
        # En production, ce sera l'URL de ton app Flutter avec le token en paramètre
        reset_url = f"{settings.FRONTEND_URL if hasattr(settings, 'FRONTEND_URL') else 'http://localhost:3000'}/reset-password?token={token_obj.token}"
        
        # Envoyer l'email
        try:
            send_mail(
                subject='Réinitialisation de votre mot de passe - AgriDecis',
                message=f'''
Bonjour,

Vous avez demandé à réinitialiser votre mot de passe.

Cliquez sur le lien suivant pour définir un nouveau mot de passe dans les 2 minutes :
{reset_url}

IMPORTANT : Ce lien expire dans 2 minutes. Si vous ne cliquez pas dans ce délai, le lien ne sera plus valable et vous devrez reprendre le processus de réinitialisation.

Ce lien ne peut être utilisé qu'une seule fois.

Si vous n'avez pas demandé cette réinitialisation, ignorez cet email.

Cordialement,
L'équipe AgriDecis
                ''',
                from_email=settings.DEFAULT_FROM_EMAIL if hasattr(settings, 'DEFAULT_FROM_EMAIL') else 'noreply@agridecis.com',
                recipient_list=[email],
                fail_silently=False,
            )
        except Exception as e:
            # En cas d'erreur d'envoi, on peut logger l'erreur
            print(f"Erreur envoi email: {e}")
            # On retourne quand même un succès pour ne pas révéler l'erreur
        
        return Response({
            'success': True,
            'message': 'Si cet email existe, vous recevrez un lien de réinitialisation.'
        }, status=status.HTTP_200_OK)
    
    return Response({
        'success': False,
        'errors': serializer.errors
    }, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
@permission_classes([AllowAny])
def confirmation_reinitialisation(request):
    """
    Endpoint pour confirmer la réinitialisation avec le token.
    Le token doit être valide (non expiré et non utilisé).
    """
    serializer = ConfirmationReinitialisationSerializer(data=request.data)
    if serializer.is_valid():
        utilisateur = serializer.save()
        
        if utilisateur:
            # Créer une entrée dans l'historique
            role = 'ADMIN' if isinstance(utilisateur, Administrateur) else \
                   'AGRICULTEUR' if isinstance(utilisateur, Agriculteur) else 'AGRONOME'
            creer_entree_historique(
                utilisateur.email,
                role,
                'REINITIALISATION_MOT_DE_PASSE',
                'Mot de passe réinitialisé avec succès'
            )
            
            return Response({
                'success': True,
                'message': 'Mot de passe réinitialisé avec succès. Vous pouvez maintenant vous connecter.'
            }, status=status.HTTP_200_OK)
        else:
            return Response({
                'success': False,
                'message': 'Erreur lors de la réinitialisation.'
            }, status=status.HTTP_400_BAD_REQUEST)
    
    return Response({
        'success': False,
        'errors': serializer.errors
    }, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET'])
@permission_classes([IsAuthenticatedUser])
def mon_historique(request):
    """Historique des actions de l'utilisateur connecté (filtré par son email)."""
    email = request.user.email
    qs = Historique.objects.filter(emailUtilisateur=email).order_by('-dateAction')
    try:
        page = max(1, int(request.query_params.get('page', 1)))
    except ValueError:
        page = 1
    page_size = min(50, max(10, int(request.query_params.get('page_size', 20))))
    start = (page - 1) * page_size
    items = qs[start:start + page_size]
    return Response({
        'success': True,
        'historique': [
            {'action': h.action, 'details': h.details, 'dateAction': h.dateAction.isoformat()}
            for h in items
        ],
        'page': page,
        'page_size': page_size,
        'total': qs.count(),
    }, status=status.HTTP_200_OK)


@api_view(['POST'])
@permission_classes([AllowAny])
def refresh_token(request):
    """
    Échange un refresh_token contre un nouveau access (et optionnellement refresh).
    Body: { "refresh": "<refresh_token>" }
    """
    from .auth_backend import _get_jwt_secret, _get_jwt_algorithm, get_user_from_role_id
    import jwt
    refresh = request.data.get('refresh')
    if not refresh:
        return Response(
            {'success': False, 'errors': {'refresh': ['Ce champ est requis.']}},
            status=status.HTTP_400_BAD_REQUEST
        )
    try:
        payload = jwt.decode(
            refresh,
            _get_jwt_secret(),
            algorithms=[_get_jwt_algorithm()],
        )
    except jwt.ExpiredSignatureError:
        return Response(
            {'success': False, 'message': 'Refresh token expiré.'},
            status=status.HTTP_401_UNAUTHORIZED
        )
    except jwt.InvalidTokenError:
        return Response(
            {'success': False, 'message': 'Refresh token invalide.'},
            status=status.HTTP_401_UNAUTHORIZED
        )
    if payload.get('type') != 'refresh':
        return Response(
            {'success': False, 'message': 'Type de token invalide.'},
            status=status.HTTP_401_UNAUTHORIZED
        )
    user_instance = get_user_from_role_id(payload.get('role'), payload.get('user_id'))
    if not user_instance or not getattr(user_instance, 'actif', True):
        return Response(
            {'success': False, 'message': 'Utilisateur introuvable ou désactivé.'},
            status=status.HTTP_401_UNAUTHORIZED
        )
    tokens = create_tokens_for_user(user_instance)
    return Response({
        'success': True,
        'access': tokens['access'],
        'refresh': tokens['refresh'],
        'access_expires': tokens['access_expires'],
        'refresh_expires': tokens['refresh_expires'],
    }, status=status.HTTP_200_OK)
