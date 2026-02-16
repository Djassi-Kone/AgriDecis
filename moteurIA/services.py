"""
Services IA : YOLO (diagnostic image) et Ollama (chat conseils).
Pour YOLO : intégrer un modèle entraîné (ex. ultralytics) et appeler run_inference(image_path).
Pour Ollama : appeler l'API HTTP locale (généralement http://localhost:11434/api/generate).
"""
import json
import os


def run_yolo_inference(image_path):
    """
    Lance l'inférence YOLO sur l'image et retourne un dict :
    { "resume": "texte court", "details": {...}, "scoreConfiance": 0.95 }
    À remplacer par l'appel à votre modèle entraîné (ex. ultralytics YOLO).
    """
    # Placeholder : à remplacer par un vrai modèle
    # Exemple avec ultralytics :
    # from ultralytics import YOLO
    # model = YOLO("path/to/your/best.pt")
    # results = model(image_path)
    # ... construire resume, details, score
    if not image_path or not os.path.isfile(image_path):
        return {"resume": "Image non disponible.", "details": None, "scoreConfiance": 0.0}
    return {
        "resume": "Diagnostic placeholder. Intégrez votre modèle YOLO dans run_yolo_inference (moteurIA/services.py).",
        "details": {"model": "YOLO", "status": "à_connecter"},
        "scoreConfiance": 0.0,
    }


def ollama_chat(message, historique=None, contexte=None):
    """
    Envoie un message à Ollama et retourne la réponse (texte).
    historique: liste de { "role": "user"|"assistant", "content": "..." }
    contexte: dict optionnel (culture, météo, etc.) pour le prompt système.
    """
    try:
        import requests
        url = os.environ.get("OLLAMA_URL", "http://localhost:11434/api/chat")
        payload = {
            "model": os.environ.get("OLLAMA_MODEL", "llama2"),
            "messages": historique or [],
            "stream": False,
        }
        if contexte:
            system = f"Tu es un assistant conseil agricole. Contexte: {json.dumps(contexte, ensure_ascii=False)}"
            payload["messages"] = [{"role": "system", "content": system}] + (payload["messages"] or [])
        payload["messages"].append({"role": "user", "content": message})
        r = requests.post(url, json=payload, timeout=60)
        r.raise_for_status()
        data = r.json()
        return data.get("message", {}).get("content", "Pas de réponse.")
    except Exception as e:
        return f"Erreur service conseils (Ollama): {e}. Vérifiez qu'Ollama tourne et que le modèle est téléchargé."
