# Sécurité - AgriDecis

## Authentification

- **JWT** : Les tokens (access + refresh) sont signés avec `JWT_SECRET_KEY` (ou `SECRET_KEY`). En production, utiliser une clé dédiée et la stocker en variable d'environnement.
- **Access token** : durée courte (1 h par défaut). À envoyer dans l'en-tête : `Authorization: Bearer <access>`.
- **Refresh token** : durée plus longue (7 jours). Utiliser l'endpoint `POST /api/refresh/` avec `{"refresh": "<refresh_token>"}` pour obtenir un nouveau couple de tokens.
- Jamais exposer les mots de passe en clair : toujours les hasher (Django `make_password` / `check_password`).

## Données sensibles

- Pas de renvoi du champ `motDePasse` (ni en lecture) dans les réponses API.
- Les serializers et vues n'exposent que les champs nécessaires (id, nom, prénom, email, rôle, etc.).
- En production : utiliser **HTTPS** uniquement, et définir `DEBUG=False`, `SECURE_SSL_REDIRECT=True`, `SESSION_COOKIE_SECURE=True`, `CSRF_COOKIE_SECURE=True` (gérés dans `settings.py` si `DEBUG=False`).

## CORS et origines

- En production, définir `CORS_ALLOWED_ORIGINS` (ou la variable d'environnement `CORS_ALLOWED_ORIGINS`) avec les origines exactes de l'app Flutter (ex. `https://app.agridecis.com`).
- Pas d'utilisation de `CORS_ALLOW_ALL_ORIGINS` en production.

## Rate limiting

- Limitation par défaut : **anonymes** 30 req/h, **utilisateurs authentifiés** 200 req/h (configurable dans `REST_FRAMEWORK['DEFAULT_THROTTLE_RATES']`).
- Permet de limiter les abus (bruteforce login, spam).

## Permissions par rôle

- Chaque endpoint métier est protégé par des permissions (admin, agriculteur, agronome) via `users.permissions`.
- Les endpoints publics (sans JWT) sont limités à : login, inscription, refresh, demande/confirmation réinitialisation mot de passe.

## Recommandations production

1. **Variables d'environnement** : `DJANGO_SECRET_KEY`, `JWT_SECRET_KEY`, `DJANGO_DEBUG=False`, `ALLOWED_HOSTS`, `CORS_ALLOWED_ORIGINS`, `DATABASE_URL` (si PostgreSQL), configuration email SMTP.
2. **Base de données** : MySQL avec utilisateur dédié et accès restreint.
3. **Fichiers uploadés** : stocker les médias sur un stockage sécurisé (S3, etc.) et ne pas les servir depuis le même domaine que l’API si possible.
4. **Logs** : Pas de log sur les tokens ni les mots de passe ; logger les échecs d’auth et les actions sensibles (historique en place).
