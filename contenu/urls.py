from django.urls import path
from . import views

app_name = 'contenu'

urlpatterns = [
    path('api/contenus/', views.liste_contenus, name='liste_contenus'),
    path('api/contenus/<int:pk>/', views.detail_contenu, name='detail_contenu'),
    path('api/contenus/<int:pk>/consulter/', views.consulter_contenu, name='consulter_contenu'),
    path('api/contenus/<int:pk>/like/', views.like_contenu, name='like_contenu'),
    path('api/contenus/<int:pk>/unlike/', views.unlike_contenu, name='unlike_contenu'),
    path('api/contenus/<int:pk>/commenter/', views.commenter_contenu, name='commenter_contenu'),
    path('api/contenus/<int:pk>/telecharger/', views.telecharger_contenu, name='telecharger_contenu'),
    path('api/admin/contenus/<int:pk>/desactiver/', views.desactiver_contenu, name='desactiver_contenu'),
    path('api/admin/contenus/<int:pk>/reactiver/', views.reactiver_contenu, name='reactiver_contenu'),
]
