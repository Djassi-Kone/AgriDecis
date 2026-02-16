from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from django.utils import timezone
from users.permissions import IsAuthenticatedUser, IsAdmin
from .models import SeuilAlerteMeteo, ParametresNotification
from .services import get_previsions, geocode_ville, verifier_seuils_et_alerter


@api_view(['GET'])
@permission_classes([IsAuthenticatedUser])
def previsions(request):
    """
    Prévisions météo. Paramètres optionnels : lat, lon (ou ville), jours.
    Si l'utilisateur est agriculteur et a une localisation, on peut l'utiliser pour geocoder.
    """
    lat = request.query_params.get('lat', type=float)
    lon = request.query_params.get('lon', type=float)
    ville = request.query_params.get('ville', '').strip()
    jours = request.query_params.get('jours', 7)

    if lat is None or lon is None:
        if ville:
            geo = geocode_ville(ville)
            if geo:
                lat, lon = geo["lat"], geo["lon"]
            else:
                return Response(
                    {'success': False, 'message': 'Localisation introuvable pour cette ville.'},
                    status=status.HTTP_400_BAD_REQUEST
                )
        elif hasattr(request.user, 'localisation') and getattr(request.user, 'localisation', None):
            geo = geocode_ville(request.user.localisation)
            if geo:
                lat, lon = geo["lat"], geo["lon"]
            else:
                return Response(
                    {'success': False, 'message': 'Impossible de géolocaliser votre profil.'},
                    status=status.HTTP_400_BAD_REQUEST
                )
        else:
            return Response(
                {'success': False, 'message': 'Fournir lat/lon ou ville, ou définir votre localisation.'},
                status=status.HTTP_400_BAD_REQUEST
            )

    data = get_previsions(lat, lon, jours)
    if data.get("error"):
        return Response(
            {'success': False, 'message': 'Erreur service météo.', 'detail': data["error"]},
            status=status.HTTP_502_BAD_GATEWAY
        )
    # Pour les agriculteurs, vérifier les seuils et créer les notifications si dépassement
    instance = getattr(request.user, 'instance', None)
    from users.models import Agriculteur
    agriculteur = instance if isinstance(instance, Agriculteur) else None
    if agriculteur:
        alertes = verifier_seuils_et_alerter(data, getattr(agriculteur, 'localisation', '') or '', agriculteur)
    else:
        alertes = verifier_seuils_et_alerter(data, '', None)
    return Response({
        'success': True,
        'previsions': data,
        'alertes': alertes,
    }, status=status.HTTP_200_OK)


@api_view(['GET', 'PATCH'])
@permission_classes([IsAdmin])
def seuils_alerte(request):
    """
    Liste (GET) ou mise à jour (PATCH) des seuils d'alerte météo. Réservé admin.
    """
    if request.method == 'GET':
        seuils = SeuilAlerteMeteo.objects.all()
        return Response({
            'success': True,
            'seuils': [
                {
                    'id': s.id,
                    'libelle': s.libelle,
                    'typeSeuil': s.typeSeuil,
                    'valeurSeuil': s.valeurSeuil,
                    'unite': s.unite,
                    'actif': s.actif,
                    'dateModification': s.dateModification.isoformat(),
                }
                for s in seuils
            ],
        }, status=status.HTTP_200_OK)
    # PATCH : mise à jour partielle
    data = request.data
    if isinstance(data, list):
        for item in data:
            pk = item.get('id')
            if pk:
                try:
                    s = SeuilAlerteMeteo.objects.get(pk=pk)
                    if 'valeurSeuil' in item:
                        s.valeurSeuil = float(item['valeurSeuil'])
                    if 'actif' in item:
                        s.actif = bool(item['actif'])
                    if 'libelle' in item:
                        s.libelle = str(item['libelle'])[:100]
                    if 'unite' in item:
                        s.unite = str(item['unite'])[:20]
                    s.save()
                except SeuilAlerteMeteo.DoesNotExist:
                    pass
        return Response({'success': True, 'message': 'Seuils mis à jour.'}, status=status.HTTP_200_OK)
    return Response({'success': False, 'errors': 'Données invalides.'}, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET', 'PATCH'])
@permission_classes([IsAdmin])
def parametres_notifications(request):
    """
    Liste (GET) ou mise à jour (PATCH) des paramètres de notifications. Réservé admin.
    """
    if request.method == 'GET':
        params = ParametresNotification.objects.all()
        return Response({
            'success': True,
            'parametres': [
                {'cle': p.cle, 'valeur': p.valeur, 'description': p.description}
                for p in params
            ],
        }, status=status.HTTP_200_OK)
    data = request.data
    if isinstance(data, dict):
        for cle, valeur in data.items():
            if not cle or not isinstance(cle, str):
                continue
            p, _ = ParametresNotification.objects.get_or_create(cle=cle[:100], defaults={'valeur': ''})
            p.valeur = str(valeur)[:5000]
            p.save()
        return Response({'success': True, 'message': 'Paramètres mis à jour.'}, status=status.HTTP_200_OK)
    return Response({'success': False, 'errors': 'Données invalides.'}, status=status.HTTP_400_BAD_REQUEST)
