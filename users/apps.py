from django.apps import AppConfig
from django.contrib.auth.hashers import make_password

class UsersConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'users'

    def ready(self):
        # On crée l'admin par défaut si il n'existe pas
        from .models import Administrateur
        if not Administrateur.objects.filter(email='djassikone22@gmail.com').exists():
            Administrateur.objects.create(
                nom='Admin',
                prenom='AgriDecis',
                email='djassikone22@gmail.com',
                motDePasse=make_password('@AdminAgriDecis26@'),  # hash du mot de passe
                actif=True
            )
            print("Administrateur par défaut créé : djassikone22@gmail.com / @AdminAgriDecis26@")