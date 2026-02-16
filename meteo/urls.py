from django.urls import path
from . import views

app_name = 'meteo'

urlpatterns = [
    path('api/meteo/previsions/', views.previsions, name='previsions'),
    path('api/admin/meteo/seuils/', views.seuils_alerte, name='seuils_alerte'),
    path('api/admin/meteo/parametres-notifications/', views.parametres_notifications, name='parametres_notifications'),
]
