"""
Commande Django pour créer l'admin initial au démarrage du système.
Usage: python manage.py create_admin
"""
from django.core.management.base import BaseCommand
from django.contrib.auth.hashers import make_password
from users.models import Administrateur


class Command(BaseCommand):
    help = 'Crée l\'administrateur initial du système'

    def add_arguments(self, parser):
        parser.add_argument(
            '--email',
            type=str,
            default='djassikone22@gmail.com',
            help='Email de l\'administrateur',
        )
        parser.add_argument(
            '--password',
            type=str,
            default='@AdminAgriDecis26@',
            help='Mot de passe de l\'administrateur',
        )
        parser.add_argument(
            '--nom',
            type=str,
            default='Admin',
            help='Nom de l\'administrateur',
        )
        parser.add_argument(
            '--prenom',
            type=str,
            default='AgriDecis',
            help='Prénom de l\'administrateur',
        )

    def handle(self, *args, **options):
        email = options['email']
        password = options['password']
        nom = options['nom']
        prenom = options['prenom']

        # Vérifier si un admin existe déjà
        if Administrateur.objects.filter(email=email).exists():
            self.stdout.write(
                self.style.WARNING(f'Un administrateur avec l\'email {email} existe déjà.')
            )
            return

        # Créer l'admin
        admin = Administrateur.objects.create(
            email=email,
            motDePasse=make_password(password),
            nom=nom,
            prenom=prenom,
            actif=True,
        )

        self.stdout.write(
            self.style.SUCCESS(
                f'Administrateur créé avec succès:\n'
                f'  Email: {admin.email}\n'
                f'  Nom: {admin.nom} {admin.prenom}\n'
                f'  Mot de passe: {password}'
            )
        )
