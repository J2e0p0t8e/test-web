from django.contrib import admin
from .models import Utilisateur, Competence, UserCompetence, Disponibilite, CodeVerification

@admin.register(Utilisateur)
class UtilisateurAdmin(admin.ModelAdmin):
    list_display = ['email', 'nom', 'prenom', 'filiere', 'niveau', 'is_active']
    search_fields = ['email', 'nom', 'prenom']
    list_filter = ['filiere', 'niveau', 'is_active']

@admin.register(Competence)
class CompetenceAdmin(admin.ModelAdmin):
    list_display = ['nom']
    search_fields = ['nom']

admin.site.register(UserCompetence)
admin.site.register(Disponibilite)
admin.site.register(CodeVerification)
