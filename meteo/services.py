"""
Service météo : appel API externe (Open-Meteo, gratuit sans clé) et comparaison aux seuils.
"""
import requests
from django.conf import settings
from .models import SeuilAlerteMeteo


OPEN_METEO_BASE = "https://api.open-meteo.com/v1/forecast"


def get_previsions(lat, lon, jours=7):
    """
    Récupère les prévisions météo pour (lat, lon).
    Retourne un dict avec températures, vent, pluie, etc. ou None en cas d'erreur.
    """
    params = {
        "latitude": lat,
        "longitude": lon,
        "daily": "temperature_2m_max,temperature_2m_min,precipitation_sum,windspeed_10m_max",
        "timezone": "auto",
        "forecast_days": min(int(jours), 16),
    }
    try:
        r = requests.get(OPEN_METEO_BASE, params=params, timeout=10)
        r.raise_for_status()
        data = r.json()
        return {
            "latitude": data.get("latitude"),
            "longitude": data.get("longitude"),
            "timezone": data.get("timezone"),
            "daily": data.get("daily", {}),
            "generationtime_ms": data.get("generationtime_ms"),
        }
    except Exception as e:
        return {"error": str(e)}


def geocode_ville(nom_ville):
    """
    Geocoding simple via Open-Meteo Geocoding API pour obtenir lat/lon à partir d'un nom de lieu.
    """
    url = "https://geocoding-api.open-meteo.com/v1/search"
    try:
        r = requests.get(url, params={"name": nom_ville, "count": 1}, timeout=5)
        r.raise_for_status()
        data = r.json()
        results = data.get("results", [])
        if results:
            r0 = results[0]
            return {"lat": r0["latitude"], "lon": r0["longitude"], "name": r0.get("name", nom_ville)}
    except Exception:
        pass
    return None


def verifier_seuils_et_alerter(previsions, localisation_label, agriculteur=None):
    """
    Compare les prévisions aux seuils actifs et retourne la liste des alertes (sans forcément envoyer les notifications).
    Si agriculteur est fourni, crée les notifications (contenu.Notification) pour lui.
    """
    from contenu.models import Notification
    alertes = []
    daily = previsions.get("daily") or {}
    if not daily:
        return alertes
    temps = daily.get("time", [])
    temp_max = daily.get("temperature_2m_max", [])
    temp_min = daily.get("temperature_2m_min", [])
    vent = daily.get("windspeed_10m_max", [])
    pluie = daily.get("precipitation_sum", [])

    seuils = list(SeuilAlerteMeteo.objects.filter(actif=True))
    for i, t in enumerate(temps):
        t_max = temp_max[i] if i < len(temp_max) else None
        t_min = temp_min[i] if i < len(temp_min) else None
        v = vent[i] if i < len(vent) else None
        p = pluie[i] if i < len(pluie) else None
        for s in seuils:
            val = None
            lib = s.libelle
            if s.typeSeuil == "temperature_max" and t_max is not None:
                val = t_max
                if val >= s.valeurSeuil:
                    msg = f"Alerte {lib}: {val} {s.unite} (seuil {s.valeurSeuil}) le {t}"
                    alertes.append({"date": t, "type": s.typeSeuil, "message": msg, "valeur": val})
                    if agriculteur:
                        Notification.objects.create(agriculteur=agriculteur, message=msg)
            elif s.typeSeuil == "temperature_min" and t_min is not None:
                val = t_min
                if val <= s.valeurSeuil:
                    msg = f"Alerte {lib}: {val} {s.unite} (seuil {s.valeurSeuil}) le {t}"
                    alertes.append({"date": t, "type": s.typeSeuil, "message": msg, "valeur": val})
                    if agriculteur:
                        Notification.objects.create(agriculteur=agriculteur, message=msg)
            elif s.typeSeuil == "vent_kmh" and v is not None:
                val = v
                if val >= s.valeurSeuil:
                    msg = f"Alerte {lib}: vent {val} km/h (seuil {s.valeurSeuil}) le {t}"
                    alertes.append({"date": t, "type": s.typeSeuil, "message": msg, "valeur": val})
                    if agriculteur:
                        Notification.objects.create(agriculteur=agriculteur, message=msg)
            elif s.typeSeuil == "pluie_mm" and p is not None:
                val = p
                if val >= s.valeurSeuil:
                    msg = f"Alerte {lib}: précipitations {val} mm (seuil {s.valeurSeuil}) le {t}"
                    alertes.append({"date": t, "type": s.typeSeuil, "message": msg, "valeur": val})
                    if agriculteur:
                        Notification.objects.create(agriculteur=agriculteur, message=msg)
    return alertes
