from django.urls import path
from . import views

app_name = 'users'

urlpatterns = [
    path('api/login/', views.login, name='login'),
    path('api/refresh/', views.refresh_token, name='refresh_token'),
    path('api/mon-historique/', views.mon_historique, name='mon_historique'),
    path('api/inscription/', views.inscription, name='inscription'),
    path('api/password-reset/request/', views.demande_reinitialisation, name='demande_reinitialisation'),
    path('api/password-reset/confirm/', views.confirmation_reinitialisation, name='confirmation_reinitialisation'),
]
