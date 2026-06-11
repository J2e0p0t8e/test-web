from django.utils import timezone
from django.utils.deprecation import MiddlewareMixin


class UpdateLastActivityMiddleware(MiddlewareMixin):
    """
    Middleware pour mettre à jour la dernière activité de l'utilisateur
    à chaque requête authentifiée
    """
    
    def process_request(self, request):
        if request.user.is_authenticated:
            # Mettre à jour la dernière activité
            request.user.derniere_activite = timezone.now()
            request.user.save(update_fields=['derniere_activite'])
        return None

# Made with Bob
