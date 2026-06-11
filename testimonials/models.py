from django.db import models
from accounts.models import Utilisateur

# MODELE : Temoignage

class Temoignage(models.Model):
    class Statut(models.TextChoices):
        EN_ATTENTE = 'en_attente', 'En attente'
        APPROUVE = 'approuve', 'Approuvé'
        REJETE = 'rejete', 'Rejeté'
    
    auteur        = models.ForeignKey(
        Utilisateur,
        on_delete=models.CASCADE,
        related_name='temoignages'
    )
    mentor        = models.ForeignKey(
        Utilisateur,
        on_delete=models.CASCADE,
        related_name='temoignages_recus',
        null=True,
        blank=True,
        help_text='Mentor concerné par le témoignage (optionnel)'
    )
    titre         = models.CharField(max_length=200)
    contenu       = models.TextField()
    note          = models.IntegerField(
        choices=[(i, i) for i in range(1, 6)],
        help_text='Note de 1 à 5 étoiles'
    )
    statut        = models.CharField(
        max_length=15,
        choices=Statut.choices,
        default=Statut.EN_ATTENTE
    )
    date_creation = models.DateTimeField(auto_now_add=True)
    date_approbation = models.DateTimeField(null=True, blank=True)
    
    def __str__(self):
        return f"{self.titre} - {self.auteur} ({self.note}★)"
    
    class Meta:
        ordering = ['-date_creation']
        verbose_name = 'Témoignage'
        verbose_name_plural = 'Témoignages'

# Made with Bob
