from django.db import models
from accounts.models import Utilisateur

# MODELE : Conversation

class Conversation(models.Model):
    mentor        = models.ForeignKey(
        Utilisateur,
        on_delete=models.CASCADE,
        related_name='conv_mentor'
    )
    mentore       = models.ForeignKey(
        Utilisateur,
        on_delete=models.CASCADE,
        related_name='conv_mentore'
    )
    date_creation = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"Conversation {self.mentor} ↔ {self.mentore}"
    
    def derniers_messages(self):
        return self.messages.order_by('-date_envoi')[:20]
    
    def messages_non_lus(self, utilisateur):
        return self.messages.filter(lu=False).exclude(expediteur=utilisateur).count()
    
    class Meta:
        ordering = ['-date_creation']
        unique_together = ('mentor', 'mentore')

# MODELE : Message

class Message(models.Model):
    TYPE_CHOICES = [
        ('text', 'Texte'),
        ('image', 'Image'),
        ('video', 'Vidéo'),
        ('audio', 'Audio'),
        ('document', 'Document'),
    ]
    
    conversation  = models.ForeignKey(
        Conversation,
        on_delete=models.CASCADE,
        related_name='messages'
    )
    expediteur    = models.ForeignKey(
        Utilisateur,
        on_delete=models.CASCADE,
        related_name='messages_envoyes'
    )
    contenu       = models.TextField(blank=True, null=True)
    type_message  = models.CharField(max_length=20, choices=TYPE_CHOICES, default='text')
    fichier       = models.FileField(upload_to='messages/fichiers/%Y/%m/', blank=True, null=True)
    date_envoi    = models.DateTimeField(auto_now_add=True)
    lu            = models.BooleanField(default=False)
    
    def __str__(self):
        if self.type_message == 'text':
            return f"{self.expediteur} ({self.date_envoi:%d/%m %H:%M}) : {self.contenu[:50]}"
        else:
            return f"{self.expediteur} ({self.date_envoi:%d/%m %H:%M}) : [{self.type_message}]"
    
    def get_file_extension(self):
        if self.fichier:
            return self.fichier.name.split('.')[-1].lower()
        return None
    
    def is_image(self):
        ext = self.get_file_extension()
        return ext in ['jpg', 'jpeg', 'png', 'gif', 'webp']
    
    def is_video(self):
        ext = self.get_file_extension()
        return ext in ['mp4', 'webm', 'ogg', 'mov']
    
    def is_audio(self):
        ext = self.get_file_extension()
        return ext in ['mp3', 'wav', 'ogg', 'm4a', 'webm']
    
    def is_document(self):
        ext = self.get_file_extension()
        return ext in ['pdf', 'doc', 'docx', 'xls', 'xlsx', 'ppt', 'pptx', 'txt']
    
    class Meta:
        ordering = ['date_envoi']
