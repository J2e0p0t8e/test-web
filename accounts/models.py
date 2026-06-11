from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.db import models
from django.utils import timezone
from datetime import timedelta


class UtilisateurManager(BaseUserManager):
    """Manager personnalisé pour le modèle Utilisateur"""
    
    def create_user(self, email, nom, prenom, telephone, password=None, **extra_fields):
        """Crée et sauvegarde un utilisateur normal"""
        if not email:
            raise ValueError("L'email est obligatoire")
        if not nom:
            raise ValueError("Le nom est obligatoire")
        if not prenom:
            raise ValueError("Le prénom est obligatoire")
        if not telephone:
            raise ValueError("Le téléphone est obligatoire")
        
        email = self.normalize_email(email)
        user = self.model(
            email=email,
            nom=nom,
            prenom=prenom,
            telephone=telephone,
            **extra_fields
        )
        user.set_password(password)
        user.save(using=self._db)
        return user
    
    def create_superuser(self, email, nom, prenom, telephone, password=None, **extra_fields):
        """Crée et sauvegarde un superutilisateur"""
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('is_active', True)
        
        if extra_fields.get('is_staff') is not True:
            raise ValueError('Le superutilisateur doit avoir is_staff=True.')
        if extra_fields.get('is_superuser') is not True:
            raise ValueError('Le superutilisateur doit avoir is_superuser=True.')
        
        return self.create_user(email, nom, prenom, telephone, password, **extra_fields)


class Utilisateur(AbstractUser):
    FILIERES = [
        ('IA', 'Intelligence Artificielle (IA)'),
        ('IM', 'Internet et Multimédia (IM)'),
        ('GL', 'Génie Logiciel (GL)'),
        ('SE_IOT', 'Systèmes Embarqués & IoT (SE&IoT)'),
        ('SI', 'Sécurité Informatique (SI)'),
    ]
    NIVEAUX = [
        ('L1', 'Licence 1'),
        ('L2', 'Licence 2'),
        ('L3', 'Licence 3'),
    ]
    FORMAT_PREFERENCES = [
        ('en_ligne', 'En ligne'),
        ('presentiel', 'Présentiel'),
        ('les_deux', 'Les deux'),
    ]

    username = None
    email = models.EmailField(unique=True)
    telephone = models.CharField(max_length=20, unique=True)
    nom = models.CharField(max_length=100)
    prenom = models.CharField(max_length=100)
    filiere = models.CharField(max_length=20, choices=FILIERES, blank=True)
    niveau = models.CharField(max_length=10, choices=NIVEAUX, blank=True)
    format_preference = models.CharField(
        max_length=20,
        choices=FORMAT_PREFERENCES,
        default='les_deux',
        verbose_name="Format préféré"
    )
    bio = models.TextField(blank=True)
    photo_profil = models.ImageField(upload_to='profils/', null=True, blank=True)
    date_inscription = models.DateTimeField(auto_now_add=True)
    derniere_activite = models.DateTimeField(null=True, blank=True, verbose_name="Dernière activité")

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['nom', 'prenom', 'telephone']
    
    objects = UtilisateurManager()

    def __str__(self):
        return f'{self.prenom} {self.nom}'
    
    def est_en_ligne(self):
        """Retourne True si l'utilisateur a été actif dans les 5 dernières minutes"""
        if not self.derniere_activite:
            return False
        return timezone.now() - self.derniere_activite < timedelta(minutes=5)
    
    def mettre_a_jour_activite(self):
        """Met à jour la dernière activité de l'utilisateur"""
        self.derniere_activite = timezone.now()
        self.save(update_fields=['derniere_activite'])


class Competence(models.Model):
    nom = models.CharField(max_length=100, unique=True)

    def __str__(self):
        return self.nom


class UserCompetence(models.Model):
    TYPES = [('force', 'Force'), ('lacune', 'Lacune')]
    utilisateur = models.ForeignKey(Utilisateur, on_delete=models.CASCADE, related_name='competences')
    competence = models.ForeignKey(Competence, on_delete=models.CASCADE)
    type_competence = models.CharField(max_length=10, choices=TYPES)

    class Meta:
        unique_together = ('utilisateur', 'competence', 'type_competence')


class Disponibilite(models.Model):
    JOURS = [
        ('lundi', 'Lundi'), ('mardi', 'Mardi'), ('mercredi', 'Mercredi'),
        ('jeudi', 'Jeudi'), ('vendredi', 'Vendredi'),
        ('samedi', 'Samedi'), ('dimanche', 'Dimanche'),
    ]
    utilisateur = models.ForeignKey(Utilisateur, on_delete=models.CASCADE, related_name='disponibilites')
    jour = models.CharField(max_length=10, choices=JOURS)
    heure_debut = models.TimeField()
    heure_fin = models.TimeField()


class CodeVerification(models.Model):
    utilisateur = models.ForeignKey(Utilisateur, on_delete=models.CASCADE)
    code = models.CharField(max_length=6)
    expire_le = models.DateTimeField()

    def __str__(self):
        return f'Code de {self.utilisateur.email}'
