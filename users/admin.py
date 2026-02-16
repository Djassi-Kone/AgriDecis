# from django.contrib import admin
# # classes utilisateur
# from .models import Administrateur, Agriculteur, Agronome

# # classes liées au contenu, questions, réponses
# from contenu.models import Contenu, Question, Reponse, Notification, ContenuConsulter

# admin.site.register(Administrateur)
# admin.site.register(Agriculteur)
# admin.site.register(Agronome)
# admin.site.register(Contenu)
# admin.site.register(Question)
# admin.site.register(Reponse)
# admin.site.register(Notification)
# admin.site.register(ContenuConsulter)


from django.contrib import admin
from .models import Administrateur, Agriculteur, Agronome

# Inscription des utilisateurs dans l'admin
@admin.register(Administrateur)
class AdministrateurAdmin(admin.ModelAdmin):
    list_display = ('id', 'nom', 'prenom', 'email', 'actif', 'dateCreation')
    search_fields = ('nom', 'prenom', 'email')
    list_filter = ('actif', 'dateCreation')

@admin.register(Agriculteur)
class AgriculteurAdmin(admin.ModelAdmin):
    list_display = ('id', 'nom', 'prenom', 'email', 'localisation', 'typeCulture', 'actif', 'dateCreation')
    search_fields = ('nom', 'prenom', 'email', 'localisation')
    list_filter = ('actif', 'typeCulture', 'dateCreation')

@admin.register(Agronome)
class AgronomeAdmin(admin.ModelAdmin):
    list_display = ('id', 'nom', 'prenom', 'email', 'specialite', 'actif', 'dateCreation')
    search_fields = ('nom', 'prenom', 'email', 'specialite')
    list_filter = ('actif', 'specialite', 'dateCreation')
