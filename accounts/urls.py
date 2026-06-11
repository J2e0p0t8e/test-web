from django.urls import path
from . import views

urlpatterns = [
    path('inscription/', views.inscription, name='inscription'),
    path('valider-code/', views.valider_code, name='valider_code'),
    path('connexion/', views.connexion, name='connexion'),
    path('deconnexion/', views.deconnexion, name='deconnexion'),
    path('mot-de-passe-oublie/', views.mot_de_passe_oublie, name='mot_de_passe_oublie'),
    path('valider-code-reset/', views.valider_code_reset, name='valider_code_reset'),
    path('nouveau-mot-de-passe/', views.nouveau_mot_de_passe, name='nouveau_mot_de_passe'),
    path('profil/', views.voir_profil, name='voir_profil'),
    path('profil/<int:user_id>/', views.voir_profil, name='voir_profil_autre'),
    path('profil/modifier/', views.modifier_profil, name='modifier_profil'),
    path('configurer/profil/', views.configurer_profil, name='configurer_profil'),
    path('configurer/competences/', views.configurer_competences, name='configurer_competences'),
    path('configurer/disponibilites/', views.configurer_disponibilites, name='configurer_disponibilites'),
    path('changer-mot-de-passe/', views.changer_mot_de_passe, name='changer_mot_de_passe'),
    path('desactiver-compte/', views.desactiver_compte, name='desactiver_compte'),
    path('supprimer-compte/', views.supprimer_compte, name='supprimer_compte'),
    path('changer-email/', views.changer_email, name='changer_email'),
    path('valider-nouveau-email/', views.valider_nouveau_email, name='valider_nouveau_email'),
    path('changer-telephone/', views.changer_telephone, name='changer_telephone'),
    path('dashboard/', views.dashboard, name='dashboard'),
]
