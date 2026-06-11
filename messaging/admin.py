from django.contrib import admin
from .models import Conversation, Message

@admin.register(Conversation)
class ConversationAdmin(admin.ModelAdmin):
    list_display = ['mentor', 'mentore', 'date_creation']
    search_fields = ['mentor__email', 'mentore__email']

@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ['conversation', 'expediteur', 'date_envoi', 'lu']
    list_filter = ['lu', 'date_envoi']
