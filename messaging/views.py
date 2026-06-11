from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages as django_messages
from django.db.models import Q
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from .models import Conversation, Message
from accounts.models import Utilisateur


# --- LISTE DES CONVERSATIONS --------------------------------
@login_required
def liste_conversations(request):
    """Affiche toutes les conversations de l'utilisateur"""
    conversations = Conversation.objects.filter(
        Q(mentor=request.user) | Q(mentore=request.user)
    ).select_related('mentor', 'mentore').order_by('-date_creation')
    
    # Ajouter le nombre de messages non lus et le statut en ligne pour chaque conversation
    for conv in conversations:
        conv.nb_non_lus = conv.messages_non_lus(request.user)
        # Déterminer l'autre participant et son statut
        autre = conv.mentore if request.user == conv.mentor else conv.mentor
        conv.autre_participant = autre
        conv.autre_en_ligne = autre.est_en_ligne()
    
    return render(request, 'messaging/conversations.html', {
        'conversations': conversations,
    })


# --- VOIR UNE CONVERSATION ----------------------------------
@login_required
def voir_conversation(request, conversation_id):
    """Affiche une conversation et ses messages"""
    conversation = get_object_or_404(Conversation, id=conversation_id)
    
    # Vérifier que l'utilisateur fait partie de la conversation
    if request.user != conversation.mentor and request.user != conversation.mentore:
        django_messages.error(request, "Vous n'avez pas accès à cette conversation.")
        return redirect('liste_conversations')
    
    # Récupérer tous les messages
    messages_list = conversation.messages.all().select_related('expediteur').order_by('date_envoi')
    
    # Marquer les messages comme lus
    Message.objects.filter(
        conversation=conversation,
        lu=False
    ).exclude(expediteur=request.user).update(lu=True)
    
    # Déterminer l'autre participant et son statut en ligne
    autre_participant = conversation.mentore if request.user == conversation.mentor else conversation.mentor
    
    return render(request, 'messaging/chat.html', {
        'conversation': conversation,
        'messages': messages_list,
        'autre_participant': autre_participant,
        'autre_en_ligne': autre_participant.est_en_ligne(),
    })


# --- ENVOYER UN MESSAGE -------------------------------------
@login_required
@require_POST
def envoyer_message(request, conversation_id):
    """Envoie un message dans une conversation (texte ou fichier)"""
    conversation = get_object_or_404(Conversation, id=conversation_id)
    
    # Vérifier que l'utilisateur fait partie de la conversation
    if request.user != conversation.mentor and request.user != conversation.mentore:
        return JsonResponse({'error': 'Accès non autorisé'}, status=403)
    
    contenu = request.POST.get('contenu', '').strip()
    fichier = request.FILES.get('fichier')
    
    # Au moins un contenu ou un fichier doit être fourni
    if not contenu and not fichier:
        return JsonResponse({'error': 'Le message ne peut pas être vide'}, status=400)
    
    # Déterminer le type de message
    type_message = 'text'
    if fichier:
        extension = fichier.name.split('.')[-1].lower()
        if extension in ['jpg', 'jpeg', 'png', 'gif', 'webp']:
            type_message = 'image'
        elif extension in ['mp4', 'webm', 'ogg', 'mov']:
            type_message = 'video'
        elif extension in ['mp3', 'wav', 'ogg', 'm4a', 'webm']:
            type_message = 'audio'
        elif extension in ['pdf', 'doc', 'docx', 'xls', 'xlsx', 'ppt', 'pptx', 'txt']:
            type_message = 'document'
    
    # Créer le message
    message = Message.objects.create(
        conversation=conversation,
        expediteur=request.user,
        contenu=contenu if contenu else None,
        fichier=fichier if fichier else None,
        type_message=type_message
    )
    
    # Retourner le message en JSON pour AJAX
    return JsonResponse({
        'success': True,
        'message': {
            'id': message.id,
            'contenu': message.contenu,
            'type_message': message.type_message,
            'fichier_url': message.fichier.url if message.fichier else None,
            'expediteur': message.expediteur.prenom,
            'date_envoi': message.date_envoi.strftime('%d/%m/%Y %H:%M'),
        }
    })



# --- SUPPRIMER UNE CONVERSATION -----------------------------
@login_required
def supprimer_conversation(request, conversation_id):
    """Supprime une conversation (soft delete possible)"""
    conversation = get_object_or_404(Conversation, id=conversation_id)
    
    # Vérifier que l'utilisateur fait partie de la conversation
    if request.user != conversation.mentor and request.user != conversation.mentore:
        django_messages.error(request, "Vous n'avez pas accès à cette conversation.")
        return redirect('liste_conversations')
    
    if request.method == 'POST':
        conversation.delete()
        django_messages.success(request, "Conversation supprimée avec succès.")
        return redirect('liste_conversations')
    
    return render(request, 'messaging/supprimer_conversation.html', {
        'conversation': conversation,
    })
