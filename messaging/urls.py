from django.urls import path
from . import views

urlpatterns = [
    path('', views.liste_conversations, name='liste_conversations'),
    path('conversation/<int:conversation_id>/', views.voir_conversation, name='voir_conversation'),
    path('conversation/<int:conversation_id>/envoyer/', views.envoyer_message, name='envoyer_message'),
    path('conversation/<int:conversation_id>/supprimer/', views.supprimer_conversation, name='supprimer_conversation'),
]

# Made with Bob
