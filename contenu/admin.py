from django.contrib import admin
from .models import Contenu, ContenuConsulter, Question, Reponse, Notification

@admin.register(Contenu)
class ContenuAdmin(admin.ModelAdmin):
    list_display = ('id', 'titre', 'typeContenu', 'langue', 'statutContenu', 'dateCreation')
    search_fields = ('titre', 'description', 'typeContenu', 'langue')
    list_filter = ('typeContenu', 'langue', 'statutContenu', 'dateCreation')


@admin.register(ContenuConsulter)
class ContenuConsulterAdmin(admin.ModelAdmin):
    list_display = ('idAgriculteur', 'idContenu', 'dateConsultation')
    list_filter = ('dateConsultation',)

@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = ('id', 'contenuQuestion', 'statut', 'dateQuestion', 'idAgriculteur')
    search_fields = ('contenuQuestion',)
    list_filter = ('statut', 'dateQuestion')

@admin.register(Reponse)
class ReponseAdmin(admin.ModelAdmin):
    list_display = ('id', 'contenuReponse', 'dateReponse', 'idAgronome', 'idQuestion')
    search_fields = ('contenuReponse',)
    list_filter = ('dateReponse',)

@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ('id', 'message', 'dateEnvoi', 'lu', 'idUtilisateur')
    search_fields = ('message',)
    list_filter = ('lu', 'dateEnvoi')
