from django.urls import path
from . import views

urlpatterns = [
    path('', views.accueil_matching, name='accueil_matching'),
    path('offres/', views.liste_offres, name='liste_offres'),
    path('offres/creer/', views.creer_offre, name='creer_offre'),
    path('offres/<int:offre_id>/supprimer/', views.supprimer_offre, name='supprimer_offre'),
    path('resultats/', views.resultats_matching, name='resultats_matching'),
    path('inviter/<int:mentor_id>/', views.envoyer_invitation, name='envoyer_invitation'),
    path('inviter/<int:mentor_id>/<int:competence_id>/', views.envoyer_invitation, name='envoyer_invitation_competence'),
    path('invitation/<int:demande_id>/repondre/', views.repondre_invitation, name='repondre_invitation'),
    path('invitations/', views.mes_invitations, name='mes_invitations'),
]
