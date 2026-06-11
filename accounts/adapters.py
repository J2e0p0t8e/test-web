from allauth.account.adapter import DefaultAccountAdapter
from allauth.socialaccount.adapter import DefaultSocialAccountAdapter
from django.shortcuts import redirect
from django.urls import reverse


class CustomAccountAdapter(DefaultAccountAdapter):
    """
    Adapter personnalisé pour gérer le flux d'inscription classique
    """
    def get_login_redirect_url(self, request):
        """Redirection après connexion"""
        user = request.user
        
        # Si l'utilisateur n'a pas complété son profil, rediriger vers le profil
        if not user.filiere or not user.niveau:
            return reverse('configurer_profil')
        
        return '/dashboard/'


class CustomSocialAccountAdapter(DefaultSocialAccountAdapter):
    """
    Adapter personnalisé pour gérer le flux d'inscription via Google
    """
    def pre_social_login(self, request, sociallogin):
        """
        Appelé avant la connexion sociale
        Permet de lier un compte existant si l'email correspond
        """
        # Si l'utilisateur est déjà connecté, ne rien faire
        if sociallogin.is_existing:
            return
        
        # Récupérer l'email du compte Google
        email = sociallogin.account.extra_data.get('email', '').lower()
        
        if email:
            # Chercher un utilisateur existant avec cet email
            from accounts.models import Utilisateur
            try:
                user = Utilisateur.objects.get(email=email)
                # Lier le compte social à l'utilisateur existant
                sociallogin.connect(request, user)
            except Utilisateur.DoesNotExist:
                pass
    
    def save_user(self, request, sociallogin, form=None):
        """
        Créer un nouvel utilisateur à partir des données Google
        """
        user = super().save_user(request, sociallogin, form)
        
        # Récupérer les données du compte Google
        extra_data = sociallogin.account.extra_data
        
        # Remplir les champs de base avec les données Google
        if 'given_name' in extra_data:
            user.prenom = extra_data['given_name']
        if 'family_name' in extra_data:
            user.nom = extra_data['family_name']
        if 'picture' in extra_data:
            # On pourrait télécharger la photo de profil Google ici
            pass
        
        user.save()
        return user
    
    def get_connect_redirect_url(self, request, socialaccount):
        """
        Redirection après connexion d'un compte social à un compte existant
        """
        return '/dashboard/'
    
    def populate_user(self, request, sociallogin, data):
        """
        Remplir les données de l'utilisateur avant la sauvegarde
        """
        user = super().populate_user(request, sociallogin, data)
        
        # Récupérer les données supplémentaires de Google
        extra_data = sociallogin.account.extra_data
        
        if 'given_name' in extra_data:
            user.prenom = extra_data['given_name']
        if 'family_name' in extra_data:
            user.nom = extra_data['family_name']
        
        return user
    
    def authentication_error(self, request, provider_id, error=None, exception=None, extra_context=None):
        """
        Gérer les erreurs d'authentification
        """
        # Rediriger vers la page de connexion avec un message d'erreur
        return redirect(reverse('connexion'))

# Made with Bob
