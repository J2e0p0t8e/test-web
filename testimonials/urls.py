from django.urls import path
from . import views

urlpatterns = [
    path('', views.liste_temoignages, name='liste_temoignages'),
    path('ajouter/', views.ajouter_temoignage, name='ajouter_temoignage'),
]
