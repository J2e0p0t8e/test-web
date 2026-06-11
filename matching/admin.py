from django.contrib import admin
from .models import OffreMentorat, DemandeRelation

@admin.register(OffreMentorat)
class OffreMentoratAdmin(admin.ModelAdmin):
    list_display = ['utilisateur', 'type_offre', 'competence', 'statut', 'date_creation']
    list_filter = ['type_offre', 'statut', 'format_session']

@admin.register(DemandeRelation)
class DemandeRelationAdmin(admin.ModelAdmin):
    list_display = ['mentore', 'mentor', 'competence', 'statut', 'date_creation']
    list_filter = ['statut']