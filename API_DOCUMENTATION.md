# Documentation API - AgriDecis

Cette documentation décrit les endpoints API REST disponibles pour l'intégration avec Flutter.

## Base URL
```
http://localhost:8000/  (en développement)
```

## Endpoints d'authentification

### 1. Connexion (Login)
**POST** `/api/login/`

**Body (JSON):**
```json
{
  "identifiant": "email@example.com" ou "+22371234567",
  "motDePasse": "motdepasse123",
  "typeUtilisateur": "ADMIN" | "AGRICULTEUR" | "AGRONOME"
}
```

**Réponse succès (200):**
```json
{
  "success": true,
  "message": "Connexion réussie",
  "utilisateur": {
    "id": 1,
    "nom": "KONE",
    "prenom": "Djassi",
    "email": "djassikone22@gmail.com",
    "telephone": "+221771234567",
    "role": "AGRICULTEUR"
  },
  "dashboard_url": "/api/agriculteur/dashboard/",
  "access": "<JWT access token>",
  "refresh": "<JWT refresh token>",
  "access_expires": "...",
  "refresh_expires": "..."
}
```
**Important** : Stocker `access` et `refresh`. Pour les appels API protégés, envoyer dans les en-têtes : `Authorization: Bearer <access>`.

**Réponse erreur (400):**
```json
{
  "success": false,
  "errors": {
    "non_field_errors": ["Identifiant ou mot de passe incorrect."]
  }
}
```

**Notes:**
- Admin : uniquement email
- Agriculteur/Agronome : email OU téléphone
- Chaque utilisateur est redirigé vers son dashboard selon son rôle

---

### 2. Inscription
**POST** `/api/inscription/`

**Body (JSON):**
```json
{
  "nom": "Kone",
  "prenom": "Aïssa",
  "email": "aissatatkone3006@gamil.com",
  "telephone": "+22371234567",  // optionnel
  "motDePasse": "motdepasse123",
  "typeUtilisateur": "AGRICULTEUR" | "AGRONOME",
  // Champs spécifiques selon le type :
  "localisation": "Bamako, Mali",  // pour AGRICULTEUR
  "typeCulture": "Riz",  // pour AGRICULTEUR
  "specialite": "Céréales"  // pour AGRONOME
}
```

**Réponse succès (201):**
```json
{
  "success": true,
  "message": "Inscription réussie",
  "utilisateur": {
    "id": 1,
    "nom": "Coulibaly",
    "prenom": "MoussaJean",
    "email": "moussacoul05@gmail.com",
    "telephone": "+22371234567",
    "role": "AGRICULTEUR"
  }
}
```

**Réponse erreur (400):**
```json
{
  "success": false,
  "errors": {
    "email": ["Cet email est déjà utilisé."],
    "telephone": ["Ce numéro de téléphone est déjà utilisé."]
  }
}
```

**Notes:**
- Seuls AGRICULTEUR et AGRONOME peuvent s'inscrire
- L'admin est créé au démarrage du système (commande `python manage.py create_admin`)

---

### 3. Demande de réinitialisation de mot de passe
**POST** `/api/password-reset/request/`

**Body (JSON):**
```json
{
  "email": "agridecis@gmail.com"
}
```

**Réponse succès (200):**
```json
{
  "success": true,
  "message": "Si cet email existe, vous recevrez un lien de réinitialisation."
}
```

**Notes:**
- Un email est envoyé avec un lien contenant un token
- Le lien est valide **2 minutes** et à usage unique
- Si le délai est dépassé, l'utilisateur doit reprendre le processus
- Le message est identique même si l'email n'existe pas (sécurité)

---

### 4. Confirmation de réinitialisation de mot de passe
**POST** `/api/password-reset/confirm/`

**Body (JSON):**
```json
{
  "token": "abc123...",
  "nouveauMotDePasse": "nouveaumotdepasse123"
}
```

**Réponse succès (200):**
```json
{
  "success": true,
  "message": "Mot de passe réinitialisé avec succès. Vous pouvez maintenant vous connecter."
}
```

**Réponse erreur (400):**
```json
{
  "success": false,
  "errors": {
    "token": ["Ce lien a expiré ou a déjà été utilisé."]
  }
}
```

---

## Structure des réponses

Toutes les réponses suivent cette structure :
- `success`: booléen indiquant le succès de l'opération
- `message`: message descriptif (optionnel)
- `errors`: objet contenant les erreurs de validation (en cas d'échec)
- Données spécifiques selon l'endpoint

## Codes de statut HTTP

- `200 OK`: Succès
- `201 Created`: Ressource créée avec succès
- `400 Bad Request`: Erreur de validation ou requête invalide
- `401 Unauthorized`: Non authentifié
- `403 Forbidden`: Accès refusé
- `404 Not Found`: Ressource non trouvée
- `500 Internal Server Error`: Erreur serveur

## Authentification JWT (endpoints protégés)

Pour tous les endpoints ci-dessous (sauf login, inscription, password-reset, refresh), envoyer dans chaque requête :
```
Authorization: Bearer <access_token>
```
En cas de token expiré (401), appeler **POST /api/refresh/** avec `{"refresh": "<refresh_token>"}` pour obtenir un nouveau `access` (et `refresh`).

### Rafraîchir le token
**POST** `/api/refresh/`  
**Body:** `{"refresh": "<refresh_token>"}`  
**Réponse (200):** `{ "success": true, "access": "...", "refresh": "...", "access_expires": "...", "refresh_expires": "..." }`

---

## Météo

- **GET** `/api/meteo/previsions/?lat=14.7&lon=-17.5` ou `?ville=Dakar` ou `?jours=7` — Prévisions (utilisateur authentifié). Pour agriculteur : alertes si seuils dépassés.
- **GET** `/api/admin/meteo/seuils/` — Liste des seuils d'alerte (admin).
- **PATCH** `/api/admin/meteo/seuils/` — Mise à jour des seuils (admin).
- **GET** `/api/admin/meteo/parametres-notifications/` — Paramètres notifications (admin).
- **PATCH** `/api/admin/meteo/parametres-notifications/` — Mise à jour (admin).

## Contenus

- **GET** `/api/contenus/?page=1&type=VIDEO` — Liste des contenus (selon rôle).
- **GET** `/api/contenus/<id>/` — Détail d'un contenu.
- **POST** `/api/contenus/<id>/consulter/` — Enregistrer une consultation (agriculteur).
- **POST** `/api/contenus/<id>/like/` — Like (agriculteur).
- **POST** `/api/contenus/<id>/unlike/` — Retirer le like (agriculteur).
- **POST** `/api/contenus/<id>/commenter/` — Body: `{"texte": "..."}` (agriculteur).
- **POST** `/api/contenus/<id>/telecharger/` — Enregistrer un téléchargement (agriculteur).
- **POST** `/api/admin/contenus/<id>/desactiver/` — Désactiver un contenu (admin).
- **POST** `/api/admin/contenus/<id>/reactiver/` — Réactiver un contenu (admin).

## Diagnostics IA (YOLO)

- **POST** `/api/diagnostic/image/` — Body: `multipart/form-data`, champ `image`. Crée un diagnostic et retourne le résultat (agriculteur).
- **GET** `/api/mes-diagnostics/?page=1` — Liste des diagnostics de l'agriculteur.
- **GET** `/api/mes-diagnostics/<id>/` — Détail d'un diagnostic avec résultat.

## Chat conseils (Ollama)

- **POST** `/api/chat-conseils/` — Body: `{"message": "...", "historique": [{"role": "user"|"assistant", "content": "..."}]}`. Retourne `{"success": true, "reponse": "..."}`. Utilisateur authentifié.

## Historique

- **GET** `/api/mon-historique/?page=1&page_size=20` — Historique des actions de l'utilisateur connecté.

---

## Notes pour Flutter

1. **CORS** : Les origines sont configurées dans `settings.py` (et variables d'environnement en production).
2. **Authentification** : Stocker `access` et `refresh` après login ; envoyer `Authorization: Bearer <access>` sur tous les appels protégés ; renouveler avec `/api/refresh/` quand le serveur renvoie 401.
3. **Gestion des erreurs** : Toujours vérifier le champ `success` avant d'utiliser les données.
4. **Sécurité** : Voir `SECURITY.md` pour les bonnes pratiques (HTTPS, secrets, rate limiting).
