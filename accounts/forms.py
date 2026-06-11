from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import Utilisateur, Disponibilite, UserCompetence

class InscriptionForm(UserCreationForm):
    class Meta:
        model = Utilisateur
        fields = ['nom', 'prenom', 'email', 'telephone', 'password1', 'password2']
        widgets = {
            'nom': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Votre nom'}),
            'prenom': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Votre prénom'}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'votre.nom@ifri-uac.bj'}),
            'telephone': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '+229 XX XX XX XX'}),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['password1'].widget = forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': '••••••••'})
        self.fields['password2'].widget = forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': '••••••••'})

class ConnexionForm(forms.Form):
    identifiant = forms.CharField(label='Email ou téléphone')
    password = forms.CharField(widget=forms.PasswordInput, label='Mot de passe')

class ProfilForm(forms.ModelForm):
    class Meta:
        model = Utilisateur
        fields = ['nom', 'prenom', 'filiere', 'niveau', 'format_preference', 'bio', 'photo_profil']
        widgets = {
            'nom': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Votre nom'}),
            'prenom': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Votre prénom'}),
            'filiere': forms.Select(attrs={'class': 'form-select'}),
            'niveau': forms.Select(attrs={'class': 'form-select'}),
            'format_preference': forms.Select(attrs={'class': 'form-select'}),
            'bio': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'photo_profil': forms.FileInput(attrs={'class': 'form-control'}),
        }

class DisponibiliteForm(forms.ModelForm):
    class Meta:
        model = Disponibilite
        fields = ['jour', 'heure_debut', 'heure_fin']
