from django.contrib import admin
from .models import Temoignage

@admin.register(Temoignage)
class TemoignageAdmin(admin.ModelAdmin):
    list_display = ['titre', 'auteur', 'mentor', 'note', 'statut', 'date_creation']
    list_filter = ['statut', 'note', 'date_creation']
    search_fields = ['titre', 'contenu', 'auteur__email', 'mentor__email']
    actions = ['approuver_temoignages', 'rejeter_temoignages']
    
    def approuver_temoignages(self, request, queryset):
        queryset.update(statut=Temoignage.Statut.APPROUVE)
        self.message_user(request, f"{queryset.count()} témoignage(s) approuvé(s).")
    approuver_temoignages.short_description = "Approuver les témoignages sélectionnés"
    
    def rejeter_temoignages(self, request, queryset):
        queryset.update(statut=Temoignage.Statut.REJETE)
        self.message_user(request, f"{queryset.count()} témoignage(s) rejeté(s).")
    rejeter_temoignages.short_description = "Rejeter les témoignages sélectionnés"

# Made with Bob
