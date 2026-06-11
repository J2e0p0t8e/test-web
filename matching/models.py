from django.db import models
from accounts.models import Utilisateur, Competence

# MODELE : OffreMentorat

class OffreMentorat(models.Model):
    class Type(models.TextChoices):
        OFFRE = 'offre', 'Offre'
        DEMANDE = 'demande', 'Demande'

    class Format(models.TextChoices):
        PRESENTIEL = 'presentiel', 'Présentiel'
        EN_LIGNE = 'en_ligne', 'En ligne'
        LES_DEUX = 'les_deux', 'Les deux'

    class Statut(models.TextChoices):
        OUVERTE = 'ouverte', 'Ouverte'
        FERMEE = 'fermee', 'Fermée'

    utilisateur    = models.ForeignKey(
        Utilisateur, on_delete=models.CASCADE, related_name='offres'
    )
    type_offre     = models.CharField(max_length=10, choices=Type.choices)
    competence     = models.ForeignKey(Competence, on_delete=models.CASCADE)
    format_session = models.CharField(max_length=15, choices=Format.choices)
    statut         = models.CharField(max_length=10, choices=Statut.choices, default=Statut.OUVERTE)
    date_creation  = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.type_offre} — {self.competence} par {self.utilisateur}"
    
    class Meta:
        ordering = ['-date_creation']
        verbose_name = 'Offre de mentorat'
        verbose_name_plural = 'Offres de mentorat'

# MODELE : DemandeRelation

class DemandeRelation(models.Model):
    class Statut(models.TextChoices):
        EN_ATTENTE = 'en_attente', 'En attente'
        ACCEPTEE = 'acceptee', 'Acceptée'
        REFUSEE = 'refusee', 'Refusée'
        
    mentore       = models.ForeignKey(
        Utilisateur, on_delete=models.CASCADE, related_name='demandes_envoyees'
    )
    mentor        = models.ForeignKey(
        Utilisateur, on_delete=models.CASCADE, related_name='demandes_recues'
    )
    competence    = models.ForeignKey(Competence, on_delete=models.CASCADE)
    statut        = models.CharField(max_length=15, choices=Statut.choices, default=Statut.EN_ATTENTE)
    date_creation = models.DateTimeField(auto_now_add=True)
    message       = models.TextField(blank=True, help_text='Message de motivation')
    
    def __str__(self):
        return f"{self.mentore} → {self.mentor} ({self.competence}) : {self.statut}"
    
    class Meta:
        unique_together = ('mentore', 'mentor', 'competence')
        ordering = ['-date_creation']
        verbose_name = 'Demande de relation'
        verbose_name_plural = 'Demandes de relation'

# Made with Bob
