from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from django.utils import timezone
from django.http import JsonResponse

from .models import OffreMentorat, DemandeRelation
from .algorithm import trier_matchs, trouver_mentors_pour_competence
from accounts.models import Utilisateur, Competence
from messaging.models import Conversation


# --- LISTE DES OFFRES DE MENTORAT ---------------------------
@login_required
def liste_offres(request):
    """Affiche toutes les offres de mentorat ouvertes (y compris les siennes)"""
    offres = OffreMentorat.objects.filter(
        statut=OffreMentorat.Statut.OUVERTE
    ).select_related('utilisateur', 'competence')
    
    # Filtres optionnels
    type_offre = request.GET.get('type')
    competence_id = request.GET.get('competence')
    format_session = request.GET.get('format')
    
    if type_offre:
        offres = offres.filter(type_offre=type_offre)
    if competence_id:
        offres = offres.filter(competence_id=competence_id)
    if format_session:
        offres = offres.filter(format_session=format_session)
    
    competences = Competence.objects.all()
    
    return render(request, 'matching/offres.html', {
        'offres': offres,
        'competences': competences,
    })


# --- CRÉER UNE OFFRE DE MENTORAT ----------------------------
@login_required
def creer_offre(request):
    """Permet à un utilisateur de créer une offre de mentorat"""
    if request.method == 'POST':
        type_offre = request.POST.get('type_offre')
        competence_id = request.POST.get('competence')
        format_session = request.POST.get('format_session')
        
        if type_offre and competence_id and format_session:
            OffreMentorat.objects.create(
                utilisateur=request.user,
                type_offre=type_offre,
                competence_id=competence_id,
                format_session=format_session,
                statut=OffreMentorat.Statut.OUVERTE
            )
            messages.success(request, 'Offre créée avec succès !')
            # Rediriger vers la page d'accueil (qui affiche maintenant les offres)
            return redirect('home')
        else:
            messages.error(request, 'Veuillez remplir tous les champs.')
    
    competences = Competence.objects.all()
    return render(request, 'matching/creer_offre.html', {
        'competences': competences,
    })


# --- RÉSULTATS DE MATCHING ----------------------------------
@login_required
def resultats_matching(request):
    """Affiche les meilleurs matchs pour l'utilisateur connecté"""
    from messaging.models import Conversation
    
    competence_id = request.GET.get('competence')
    type_recherche = request.GET.get('type_recherche', 'mentor')  # 'mentor' ou 'mentore'
    
    if competence_id:
        # Recherche ciblée pour une compétence spécifique
        resultats = trouver_mentors_pour_competence(
            request.user,
            competence_id,
            limit=50  # Augmenté pour plus de résultats
        )
        competence = get_object_or_404(Competence, id=competence_id)
    else:
        # Matching global
        tous_utilisateurs = Utilisateur.objects.exclude(
            id=request.user.id
        ).filter(is_active=True)
        
        # Filtrer selon le type de recherche
        if type_recherche == 'mentor':
            # Je cherche un MENTOR = quelqu'un qui a des FORCES dans mes LACUNES
            # Donc je cherche des utilisateurs qui ont des forces
            mes_lacunes = request.user.competences.filter(
                type_competence='lacune'
            ).values_list('competence_id', flat=True)
            
            # Trouver les utilisateurs qui ont des forces dans mes lacunes
            if mes_lacunes:
                tous_utilisateurs = tous_utilisateurs.filter(
                    competences__type_competence='force',
                    competences__competence_id__in=mes_lacunes
                ).distinct()
        else:
            # Je cherche un MENTORÉ = quelqu'un qui a des LACUNES dans mes FORCES
            # Donc je cherche des utilisateurs qui ont des lacunes
            mes_forces = request.user.competences.filter(
                type_competence='force'
            ).values_list('competence_id', flat=True)
            
            # Trouver les utilisateurs qui ont des lacunes dans mes forces
            if mes_forces:
                tous_utilisateurs = tous_utilisateurs.filter(
                    competences__type_competence='lacune',
                    competences__competence_id__in=mes_forces
                ).distinct()
        
        resultats = trier_matchs(request.user, tous_utilisateurs)
        competence = None
    
    # Filtrer pour afficher UNIQUEMENT ceux avec au moins 1 compétence/matière en commun
    # Si score_competences > 0, cela signifie qu'il y a au moins 1 compétence commune
    resultats_filtres = [
        r for r in resultats
        if r['details']['competences'] > 0
    ][:50]  # Limiter à 50 résultats maximum
    
    # Ajouter l'information sur les relations existantes pour chaque résultat
    for resultat in resultats_filtres:
        utilisateur = resultat['utilisateur']
        
        # Vérifier si une relation acceptée existe (dans les deux sens)
        relation_existe = DemandeRelation.objects.filter(
            Q(mentor=request.user, mentore=utilisateur, statut=DemandeRelation.Statut.ACCEPTEE) |
            Q(mentor=utilisateur, mentore=request.user, statut=DemandeRelation.Statut.ACCEPTEE)
        ).exists()
        
        resultat['relation_existe'] = relation_existe
        
        # Si relation existe, récupérer la conversation
        if relation_existe:
            conversation = Conversation.objects.filter(
                Q(mentor=request.user, mentore=utilisateur) |
                Q(mentor=utilisateur, mentore=request.user)
            ).first()
            resultat['conversation_id'] = conversation.id if conversation else None
        else:
            resultat['conversation_id'] = None
    
    return render(request, 'matching/resultats_matching.html', {
        'resultats': resultats_filtres,
        'competence': competence,
        'total_resultats': len(resultats_filtres),
        'type_recherche': type_recherche,
    })


# --- ENVOYER UNE INVITATION ---------------------------------
@login_required
def envoyer_invitation(request, mentor_id, competence_id=None):
    """Envoie une demande de relation mentor-mentoré"""
    mentor = get_object_or_404(Utilisateur, id=mentor_id)
    
    # Si competence_id est fourni, on l'utilise
    if competence_id:
        competence = get_object_or_404(Competence, id=competence_id)
    else:
        competence = None
    
    # Récupérer les compétences du mentor (ses points forts)
    competences_mentor = mentor.competences.filter(
        type_competence='force'
    ).select_related('competence').values_list('competence', flat=True)
    
    # Si le mentor a des compétences, les afficher en priorité
    if competences_mentor:
        competences = Competence.objects.filter(id__in=competences_mentor).order_by('nom')
    else:
        # Sinon, afficher toutes les compétences
        competences = Competence.objects.all().order_by('nom')
    
    if request.method == 'POST':
        competence_id_post = request.POST.get('competence')
        message = request.POST.get('message', '')
        
        if not competence_id_post:
            messages.error(request, 'Veuillez sélectionner une compétence.')
            return render(request, 'matching/envoyer_invitation.html', {
                'mentor': mentor,
                'competence': competence,
                'competences': competences,
            })
        
        competence_selectionnee = get_object_or_404(Competence, id=competence_id_post)
        
        # Vérifier qu'une demande n'existe pas déjà
        demande_existante = DemandeRelation.objects.filter(
            mentore=request.user,
            mentor=mentor,
            competence=competence_selectionnee
        ).first()
        
        if demande_existante:
            if demande_existante.statut == DemandeRelation.Statut.EN_ATTENTE:
                messages.warning(request, 'Vous avez déjà envoyé une demande à ce mentor pour cette compétence.')
            elif demande_existante.statut == DemandeRelation.Statut.ACCEPTEE:
                messages.info(request, 'Vous êtes déjà en relation avec ce mentor pour cette compétence.')
            else:
                messages.info(request, 'Votre précédente demande a été refusée pour cette compétence.')
            return redirect('mes_invitations')
        
        DemandeRelation.objects.create(
            mentore=request.user,
            mentor=mentor,
            competence=competence_selectionnee,
            message=message,
            statut=DemandeRelation.Statut.EN_ATTENTE
        )
        
        messages.success(request, f'Invitation envoyée à {mentor.prenom} {mentor.nom} !')
        return redirect('mes_invitations')
    
    return render(request, 'matching/envoyer_invitation.html', {
        'mentor': mentor,
        'competence': competence,
        'competences': competences,
    })


# --- RÉPONDRE À UNE INVITATION ------------------------------
@login_required
def repondre_invitation(request, demande_id):
    """Permet à un mentor d'accepter ou refuser une demande"""
    demande = get_object_or_404(
        DemandeRelation,
        id=demande_id,
        mentor=request.user,
        statut=DemandeRelation.Statut.EN_ATTENTE
    )
    
    if request.method == 'POST':
        action = request.POST.get('action')
        
        if action == 'accepter':
            demande.statut = DemandeRelation.Statut.ACCEPTEE
            demande.save()
            
            # Créer une conversation entre mentor et mentoré
            conversation, created = Conversation.objects.get_or_create(
                mentor=request.user,
                mentore=demande.mentore
            )
            
            messages.success(request, f'Vous avez accepté la demande de {demande.mentore.prenom} !')
            return redirect('voir_conversation', conversation_id=conversation.id)
            
        elif action == 'refuser':
            demande.statut = DemandeRelation.Statut.REFUSEE
            demande.save()
            messages.info(request, 'Demande refusée.')
            return redirect('mes_invitations')
    
    return render(request, 'matching/repondre_invitation.html', {
        'demande': demande,
    })


# --- MES INVITATIONS ----------------------------------------
@login_required
def mes_invitations(request):
    """Affiche les invitations reçues et envoyées"""
    # Invitations reçues (je suis le mentor)
    invitations_recues = DemandeRelation.objects.filter(
        mentor=request.user
    ).select_related('mentore', 'competence').order_by('-date_creation')
    
    # Invitations envoyées (je suis le mentoré)
    invitations_envoyees = DemandeRelation.objects.filter(
        mentore=request.user
    ).select_related('mentor', 'competence').order_by('-date_creation')
    
    return render(request, 'matching/invitations.html', {
        'invitations_recues': invitations_recues,
        'invitations_envoyees': invitations_envoyees,
    })


# --- ACCUEIL MATCHING ---------------------------------------
@login_required
def accueil_matching(request):
    """Page d'accueil du module de matching"""
    # Statistiques
    mes_offres = OffreMentorat.objects.filter(utilisateur=request.user)
    invitations_en_attente = DemandeRelation.objects.filter(
        Q(mentor=request.user) | Q(mentore=request.user),
        statut=DemandeRelation.Statut.EN_ATTENTE
    ).count()
    
    relations_actives = DemandeRelation.objects.filter(
        Q(mentor=request.user) | Q(mentore=request.user),
        statut=DemandeRelation.Statut.ACCEPTEE
    ).count()
    
    return render(request, 'matching/accueil_matching.html', {
        'mes_offres': mes_offres,
        'invitations_en_attente': invitations_en_attente,
        'relations_actives': relations_actives,
    })

# Made with Bob


# --- SUPPRIMER UNE OFFRE/DEMANDE ----------------------------
@login_required
def supprimer_offre(request, offre_id):
    """Permet à un utilisateur de supprimer sa propre offre/demande"""
    offre = get_object_or_404(OffreMentorat, id=offre_id, utilisateur=request.user)
    
    if request.method == 'POST':
        offre.delete()
        messages.success(request, 'Offre/demande supprimée avec succès.')
        return redirect('home')
    
    return JsonResponse({'error': 'Méthode non autorisée'}, status=405)
