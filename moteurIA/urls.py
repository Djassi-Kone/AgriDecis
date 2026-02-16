from django.urls import path
from . import views

app_name = 'moteurIA'

urlpatterns = [
    path('api/diagnostic/image/', views.diagnostic_image, name='diagnostic_image'),
    path('api/mes-diagnostics/', views.mes_diagnostics, name='mes_diagnostics'),
    path('api/mes-diagnostics/<int:pk>/', views.detail_diagnostic, name='detail_diagnostic'),
    path('api/chat-conseils/', views.chat_conseils, name='chat_conseils'),
]
