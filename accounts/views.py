from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from datetime import timedelta
from django.core.mail import send_mail, EmailMultiAlternatives
from django.template.loader import render_to_string
import random

from .models import Utilisateur, CodeVerification, Competence, UserCompetence, Disponibilite
from .forms import InscriptionForm, ConnexionForm, ProfilForm, DisponibiliteForm


# --- INSCRIPTION -------------------------------------------
def inscription(request):
    if request.method == 'POST':
        form = InscriptionForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.is_active = False
            user.save()

            code = str(random.randint(100000, 999999))
            CodeVerification.objects.create(
                utilisateur=user,
                code=code,
                expire_le=timezone.now() + timedelta(minutes=10)
            )

            # Préparer le contexte pour le template HTML
            context = {
                'prenom': user.prenom,
                'code': code,
            }
            
            # Générer le contenu HTML de l'email
            html_content = render_to_string('emails/confirmation_code.html', context)
            
            # Créer l'email avec version HTML
            email = EmailMultiAlternatives(
                subject='🎓 Code de confirmation - IFRI MentorLink',
                body=f'Bonjour {user.prenom},\n\nVotre code de confirmation est : {code}\n\nIl expire dans 10 minutes.\n\nCordialement,\nL\'équipe IFRI MentorLink',
                from_email=None,
                to=[user.email],
            )
            email.attach_alternative(html_content, "text/html")
            email.send()

            request.session['user_id_en_attente'] = user.id
            messages.success(request, 'Un code de confirmation a été envoyé à votre email.')
            return redirect('valider_code')
    else:
        form = InscriptionForm()
    return render(request, 'accounts/inscription.html', {'form': form})



# --- CHANGER EMAIL -------------------------------------------
@login_required
def changer_email(request):
    if request.method == 'POST':
        new_email = request.POST.get('new_email')
        confirm_email = request.POST.get('confirm_email')
        
        # Vérifier que les emails correspondent
        if new_email != confirm_email:
            messages.error(request, 'Les emails ne correspondent pas.')
            return render(request, 'accounts/changer_email.html')
        
        # Vérifier que le nouvel email est différent
        if new_email == request.user.email:
            messages.error(request, 'Le nouvel email doit être différent de l\'email actuel.')
            return render(request, 'accounts/changer_email.html')
        
        # Vérifier que l'email n'est pas déjà utilisé
        if Utilisateur.objects.filter(email=new_email).exists():
            messages.error(request, 'Cet email est déjà utilisé par un autre compte.')
            return render(request, 'accounts/changer_email.html')
        
        # Générer et envoyer le code de confirmation
        code = str(random.randint(100000, 999999))
        
        # Supprimer les anciens codes pour cet utilisateur
        CodeVerification.objects.filter(utilisateur=request.user).delete()
        
        # Créer le nouveau code
        CodeVerification.objects.create(
            utilisateur=request.user,
            code=code,
            expire_le=timezone.now() + timedelta(minutes=15)
        )
        
        # Envoyer l'email de confirmation au NOUVEAU email
        context = {
            'prenom': request.user.prenom,
            'code': code,
        }
        html_content = render_to_string('emails/confirmation_code.html', context)
        
        email_message = EmailMultiAlternatives(
            subject='🔐 Confirmation de changement d\'email - IFRI MentorLink',
            body=f'Bonjour {request.user.prenom},\n\nVotre code de confirmation pour changer votre email est : {code}\n\nIl expire dans 15 minutes.\n\nCordialement,\nL\'équipe IFRI MentorLink',
            from_email=None,
            to=[new_email],
        )
        email_message.attach_alternative(html_content, "text/html")
        email_message.send()
        
        # Stocker le nouvel email en session
        request.session['nouveau_email'] = new_email
        
        messages.success(request, f'Un code de confirmation a été envoyé à {new_email}')
        return redirect('valider_nouveau_email')
    
    return render(request, 'accounts/changer_email.html')


# --- VALIDER NOUVEAU EMAIL -------------------------------------------
@login_required
def valider_nouveau_email(request):
    nouveau_email = request.session.get('nouveau_email')
    
    if not nouveau_email:
        messages.error(request, 'Session expirée. Veuillez recommencer.')
        return redirect('changer_email')
    
    if request.method == 'POST':
        code_saisi = request.POST.get('code')
        
        # Vérifier le code
        verification = CodeVerification.objects.filter(
            utilisateur=request.user,
            code=code_saisi,
            expire_le__gt=timezone.now()
        ).last()
        
        if verification:
            # Mettre à jour l'email
            request.user.email = nouveau_email
            request.user.save()
            
            # Supprimer le code et la session
            verification.delete()
            del request.session['nouveau_email']
            
            messages.success(request, 'Votre email a été changé avec succès !')
            return redirect('voir_profil_autre', user_id=request.user.id)
        else:
            messages.error(request, 'Code invalide ou expiré.')
    
    return render(request, 'accounts/valider_nouveau_email.html', {
        'nouveau_email': nouveau_email
    })


# --- CHANGER TÉLÉPHONE -------------------------------------------
@login_required
def changer_telephone(request):
    if request.method == 'POST':
        new_phone = request.POST.get('new_phone')
        confirm_phone = request.POST.get('confirm_phone')
        
        # Vérifier que les numéros correspondent
        if new_phone != confirm_phone:
            messages.error(request, 'Les numéros ne correspondent pas.')
            return render(request, 'accounts/changer_telephone.html')
        
        # Valider le format béninois (01XXXXXXXX - 10 chiffres commençant par 01)
        import re
        if not re.match(r'^01[0-9]{8}$', new_phone):
            messages.error(request, 'Format invalide ! Le numéro doit commencer par 01 et contenir exactement 10 chiffres.')
            return render(request, 'accounts/changer_telephone.html')
        
        # Ajouter le préfixe +229 pour le stockage
        full_phone = '+229' + new_phone
        
        # Vérifier que le nouveau numéro est différent
        if full_phone == request.user.telephone:
            messages.error(request, 'Le nouveau numéro doit être différent du numéro actuel.')
            return render(request, 'accounts/changer_telephone.html')
        
        # Vérifier que le numéro n'est pas déjà utilisé
        if Utilisateur.objects.filter(telephone=full_phone).exists():
            messages.error(request, 'Ce numéro est déjà utilisé par un autre compte.')
            return render(request, 'accounts/changer_telephone.html')
        
        # Mettre à jour le téléphone avec le format complet
        request.user.telephone = full_phone
        request.user.save()
        
        messages.success(request, 'Votre numéro de téléphone a été changé avec succès !')
        return redirect('voir_profil_autre', user_id=request.user.id)
    
    return render(request, 'accounts/changer_telephone.html')

# --- VALIDATION CODE EMAIL ----------------------------------
def valider_code(request):
    user_id = request.session.get('user_id_en_attente')
    if not user_id:
        return redirect('inscription')

    if request.method == 'POST':
        code_saisi = request.POST.get('code')
        try:
            user = Utilisateur.objects.get(id=user_id)
            verification = CodeVerification.objects.filter(
                utilisateur=user,
                code=code_saisi,
                expire_le__gt=timezone.now()
            ).last()

            if verification:
                user.is_active = True
                user.save()
                verification.delete()
                del request.session['user_id_en_attente']
                login(request, user, backend='django.contrib.auth.backends.ModelBackend')
                messages.success(request, 'Compte activé ! Configurez votre profil.')
                return redirect('configurer_profil')
            else:
                messages.error(request, 'Code incorrect ou expiré.')
        except Utilisateur.DoesNotExist:
            messages.error(request, 'Utilisateur introuvable.')

    return render(request, 'accounts/valider_code.html')


# --- CONNEXION ----------------------------------------------
def connexion(request):
    if request.method == 'POST':
        form = ConnexionForm(request.POST)
        if form.is_valid():
            identifiant = form.cleaned_data['identifiant']
            password = form.cleaned_data['password']

            user = None
            if '@' in identifiant:
                user = authenticate(request, email=identifiant, password=password)
            else:
                try:
                    u = Utilisateur.objects.get(telephone=identifiant)
                    user = authenticate(request, email=u.email, password=password)
                except Utilisateur.DoesNotExist:
                    pass

            if user is not None:
                login(request, user)
                return redirect('dashboard')
            else:
                messages.error(request, 'Identifiant ou mot de passe incorrect.')
    else:
        form = ConnexionForm()
    return render(request, 'accounts/connexion.html', {'form': form})


# --- DÉCONNEXION --------------------------------------------
@login_required
def deconnexion(request):
    logout(request)
    return redirect('connexion')

# --- MOT DE PASSE OUBLIÉ ------------------------------------
def mot_de_passe_oublie(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        try:
            user = Utilisateur.objects.get(email=email)
            # Générer un code de réinitialisation
            code = str(random.randint(100000, 999999))
            CodeVerification.objects.filter(utilisateur=user).delete()
            CodeVerification.objects.create(
                utilisateur=user,
                code=code,
                expire_le=timezone.now() + timedelta(minutes=15)
            )
            
            # Préparer le contexte pour le template HTML
            context = {
                'prenom': user.prenom,
                'code': code,
            }
            
            # Générer le contenu HTML de l'email
            html_content = render_to_string('emails/reset_password.html', context)
            
            # Créer l'email avec version HTML
            email_message = EmailMultiAlternatives(
                subject='🔐 Réinitialisation de mot de passe - IFRI MentorLink',
                body=f'Bonjour {user.prenom},\n\nVotre code de réinitialisation est : {code}\n\nIl expire dans 15 minutes.\n\nSi vous n\'avez pas demandé cette réinitialisation, ignorez cet email.\n\nCordialement,\nL\'équipe IFRI MentorLink',
                from_email=None,
                to=[user.email],
            )
            email_message.attach_alternative(html_content, "text/html")
            email_message.send()
            
            # Stocker l'email en session pour la validation
            request.session['reset_email'] = user.email
            messages.success(request, 'Un code de réinitialisation a été envoyé à votre email.')
            return redirect('valider_code_reset')
        except Utilisateur.DoesNotExist:
            messages.error(request, 'Aucun compte associé à cet email.')
    
    return render(request, 'accounts/mot_de_passe_oublie.html')


# --- VALIDATION CODE RÉINITIALISATION -----------------------
def valider_code_reset(request):
    email = request.session.get('reset_email')
    if not email:
        messages.error(request, 'Session expirée. Veuillez recommencer.')
        return redirect('mot_de_passe_oublie')
    
    if request.method == 'POST':
        code_saisi = request.POST.get('code')
        try:
            user = Utilisateur.objects.get(email=email)
            verification = CodeVerification.objects.filter(
                utilisateur=user,
                code=code_saisi,
                expire_le__gt=timezone.now()
            ).last()
            
            if verification:
                # Code valide, stocker l'ID utilisateur pour la réinitialisation
                request.session['reset_user_id'] = user.id
                verification.delete()
                return redirect('nouveau_mot_de_passe')
            else:
                messages.error(request, 'Code incorrect ou expiré.')
        except Utilisateur.DoesNotExist:
            messages.error(request, 'Utilisateur introuvable.')
    
    return render(request, 'accounts/valider_code_reset.html')


# --- NOUVEAU MOT DE PASSE -----------------------------------
def nouveau_mot_de_passe(request):
    user_id = request.session.get('reset_user_id')
    if not user_id:
        messages.error(request, 'Session expirée. Veuillez recommencer.')
        return redirect('mot_de_passe_oublie')
    
    if request.method == 'POST':
        password1 = request.POST.get('password1')
        password2 = request.POST.get('password2')
        
        if password1 != password2:
            messages.error(request, 'Les mots de passe ne correspondent pas.')
            return render(request, 'accounts/nouveau_mot_de_passe.html')
        
        if len(password1) < 8:
            messages.error(request, 'Le mot de passe doit contenir au moins 8 caractères.')
            return render(request, 'accounts/nouveau_mot_de_passe.html')
        
        try:
            user = Utilisateur.objects.get(id=user_id)
            user.set_password(password1)
            user.save()
            
            # Nettoyer la session
            if 'reset_email' in request.session:
                del request.session['reset_email']
            if 'reset_user_id' in request.session:
                del request.session['reset_user_id']
            
            messages.success(request, 'Votre mot de passe a été réinitialisé avec succès ! Vous pouvez maintenant vous connecter.')
            return redirect('connexion')
        except Utilisateur.DoesNotExist:
            messages.error(request, 'Utilisateur introuvable.')
            return redirect('mot_de_passe_oublie')
    
    return render(request, 'accounts/nouveau_mot_de_passe.html')


# --- CONFIGURATION PROFIL (apr�s inscription) ---------------
@login_required
def configurer_profil(request):
    if request.method == 'POST':
        form = ProfilForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            form.save()
            return redirect('configurer_competences')
    else:
        form = ProfilForm(instance=request.user)
    return render(request, 'accounts/configurer_profil.html', {'form': form})


# --- CONFIGURATION COMP�TENCES ------------------------------
@login_required
def configurer_competences(request):
    competences = Competence.objects.all()
    if request.method == 'POST':
        UserCompetence.objects.filter(utilisateur=request.user).delete()
        for comp_id in request.POST.getlist('forces'):
            UserCompetence.objects.create(
                utilisateur=request.user,
                competence_id=comp_id,
                type_competence='force'
            )
        for comp_id in request.POST.getlist('lacunes'):
            UserCompetence.objects.create(
                utilisateur=request.user,
                competence_id=comp_id,
                type_competence='lacune'
            )
        return redirect('configurer_disponibilites')
    return render(request, 'accounts/configurer_competences.html', {'competences': competences})


# --- CONFIGURATION DISPONIBILIT�S ---------------------------
@login_required
def configurer_disponibilites(request):
    if request.method == 'POST':
        form = DisponibiliteForm(request.POST)
        if form.is_valid():
            dispo = form.save(commit=False)
            dispo.utilisateur = request.user
            dispo.save()
            if 'ajouter_autre' in request.POST:
                return redirect('configurer_disponibilites')
            return redirect('dashboard')
    else:
        form = DisponibiliteForm()
    return render(request, 'accounts/configurer_disponibilites.html', {'form': form})


# --- VOIR PROFIL --------------------------------------------
@login_required
def voir_profil(request, user_id=None):
    from testimonials.models import Temoignage
    
    if user_id:
        profil_utilisateur = Utilisateur.objects.get(id=user_id)
    else:
        profil_utilisateur = request.user
    
    competences = profil_utilisateur.competences.select_related('competence')
    disponibilites = profil_utilisateur.disponibilites.all()
    
    # Récupérer les témoignages approuvés pour ce mentor
    temoignages = Temoignage.objects.filter(
        mentor=profil_utilisateur,
        statut=Temoignage.Statut.APPROUVE
    ).select_related('auteur').order_by('-date_creation')[:5]
    
    return render(request, 'accounts/profil.html', {
        'profil_utilisateur': profil_utilisateur,
        'competences': competences,
        'disponibilites': disponibilites,
        'temoignages': temoignages,
    })


# --- MODIFIER PROFIL ----------------------------------------
@login_required
def modifier_profil(request):
    competences = Competence.objects.all().order_by('nom')
    
    # Récupérer les compétences actuelles de l'utilisateur
    user_forces = request.user.competences.filter(type_competence='force').values_list('competence_id', flat=True)
    user_lacunes = request.user.competences.filter(type_competence='lacune').values_list('competence_id', flat=True)
    
    if request.method == 'POST':
        form = ProfilForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            form.save()
            
            # Gérer les compétences (points forts et faibles)
            forces_ids = request.POST.getlist('points_forts')
            lacunes_ids = request.POST.getlist('points_faibles')
            
            # Supprimer les anciennes compétences
            UserCompetence.objects.filter(utilisateur=request.user).delete()
            
            # Ajouter les nouvelles compétences (points forts)
            for comp_id in forces_ids:
                UserCompetence.objects.create(
                    utilisateur=request.user,
                    competence_id=comp_id,
                    type_competence='force'
                )
            
            # Ajouter les nouvelles compétences (points faibles)
            for comp_id in lacunes_ids:
                UserCompetence.objects.create(
                    utilisateur=request.user,
                    competence_id=comp_id,
                    type_competence='lacune'
                )
            
            messages.success(request, 'Profil mis à jour avec succès.')
            return redirect('voir_profil')
    else:
        form = ProfilForm(instance=request.user)
    
    return render(request, 'accounts/modifier_profil.html', {
        'form': form,
        'competences': competences,
        'user_forces': list(user_forces),
        'user_lacunes': list(user_lacunes),
    })



# --- PAGE D'ACCUEIL (Landing Page) --------------------------
def accueil(request):
    """Page d'accueil - présentation pour non-connectés, liste offres pour connectés"""
    from matching.models import DemandeRelation, OffreMentorat
    from testimonials.models import Temoignage
    from django.db.models import Case, When, IntegerField, Q
    
    if request.user.is_authenticated:
        # UTILISATEUR CONNECTÉ : Afficher la liste des offres avec filtres
        
        # Récupérer toutes les offres ouvertes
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
    
    else:
        # UTILISATEUR NON CONNECTÉ : Afficher la page de présentation
        
        # Statistiques réelles de la base de données
        total_etudiants = Utilisateur.objects.filter(is_active=True).count()
        
        # Mentors actifs
        mentors_actifs = Utilisateur.objects.filter(
            demandes_recues__statut=DemandeRelation.Statut.ACCEPTEE
        ).distinct().count()
        
        # Taux de satisfaction
        temoignages_approuves = Temoignage.objects.filter(statut=Temoignage.Statut.APPROUVE)
        if temoignages_approuves.exists():
            from django.db.models import Avg
            moyenne_notes = temoignages_approuves.aggregate(Avg('note'))['note__avg']
            taux_satisfaction = int((moyenne_notes / 5) * 100) if moyenne_notes else 0
        else:
            taux_satisfaction = 0
        
        # Témoignages récents
        temoignages_recents = temoignages_approuves.select_related('auteur', 'mentor').order_by('-date_creation')[:6]
        
        # Quelques offres pour aperçu
        toutes_offres = OffreMentorat.objects.filter(
            statut=OffreMentorat.Statut.OUVERTE
        ).select_related('utilisateur', 'competence').order_by('-date_creation')[:20]
        
        return render(request, 'accueil.html', {
            'total_etudiants': total_etudiants,
            'mentors_actifs': mentors_actifs,
            'taux_satisfaction': taux_satisfaction,
            'temoignages': temoignages_recents,
            'toutes_offres': toutes_offres,
            'user_authenticated': False,
        })
# --- DASHBOARD ----------------------------------------------
@login_required
def dashboard(request):
    """Dashboard personnalisé avec statistiques de l'utilisateur et toutes les offres/demandes"""
    from matching.models import DemandeRelation, OffreMentorat
    from messaging.models import Conversation
    from testimonials.models import Temoignage
    
    # Statistiques personnelles
    # Relations en tant que mentor
    relations_mentor = DemandeRelation.objects.filter(
        mentor=request.user,
        statut=DemandeRelation.Statut.ACCEPTEE
    ).count()
    
    # Relations en tant que mentoré
    relations_mentore = DemandeRelation.objects.filter(
        mentore=request.user,
        statut=DemandeRelation.Statut.ACCEPTEE
    ).count()
    
    # Invitations en attente (reçues en tant que mentor)
    invitations_recues = DemandeRelation.objects.filter(
        mentor=request.user,
        statut=DemandeRelation.Statut.EN_ATTENTE
    ).count()
    
    # Invitations envoyées en attente
    invitations_envoyees = DemandeRelation.objects.filter(
        mentore=request.user,
        statut=DemandeRelation.Statut.EN_ATTENTE
    ).count()
    
    # Conversations actives
    from django.db.models import Q
    conversations_actives = Conversation.objects.filter(
        Q(mentor=request.user) | Q(mentore=request.user)
    ).count()
    
    # Offres/demandes publiées par l'utilisateur
    mes_offres = OffreMentorat.objects.filter(
        utilisateur=request.user,
        statut=OffreMentorat.Statut.OUVERTE
    ).count()
    
    # Compteur d'offres d'aide (type='offre')
    offres_aide = OffreMentorat.objects.filter(
        utilisateur=request.user,
        type_offre='offre',
        statut=OffreMentorat.Statut.OUVERTE
    ).count()
    
    # Compteur de demandes d'aide (type='demande')
    demandes_aide = OffreMentorat.objects.filter(
        utilisateur=request.user,
        type_offre='demande',
        statut=OffreMentorat.Statut.OUVERTE
    ).count()
    
    # Témoignages reçus (si l'utilisateur est mentor)
    temoignages_recus = Temoignage.objects.filter(
        mentor=request.user,
        statut=Temoignage.Statut.APPROUVE
    ).count()
    
    return render(request, 'accounts/dashboard.html', {
        'user': request.user,
        'relations_mentor': relations_mentor,
        'relations_mentore': relations_mentore,
        'invitations_recues': invitations_recues,
        'invitations_envoyees': invitations_envoyees,
        'offres_aide': offres_aide,
        'demandes_aide': demandes_aide,
        'conversations_actives': conversations_actives,
        'mes_offres': mes_offres,
        'temoignages_recus': temoignages_recus,
    })


# --- CHANGER MOT DE PASSE -------------------------------------------
@login_required
def changer_mot_de_passe(request):
    if request.method == 'POST':
        old_password = request.POST.get('old_password')
        new_password1 = request.POST.get('new_password1')
        new_password2 = request.POST.get('new_password2')
        
        # Vérifier l'ancien mot de passe
        if not request.user.check_password(old_password):
            messages.error(request, 'L\'ancien mot de passe est incorrect.')
            return render(request, 'accounts/changer_mot_de_passe.html')
        
        # Vérifier que les nouveaux mots de passe correspondent
        if new_password1 != new_password2:
            messages.error(request, 'Les nouveaux mots de passe ne correspondent pas.')
            return render(request, 'accounts/changer_mot_de_passe.html')
        
        # Vérifier la longueur minimale
        if len(new_password1) < 8:
            messages.error(request, 'Le mot de passe doit contenir au moins 8 caractères.')
            return render(request, 'accounts/changer_mot_de_passe.html')
        
        # Changer le mot de passe
        request.user.set_password(new_password1)
        request.user.save()
        
        # Reconnecter l'utilisateur
        login(request, request.user)
        
        messages.success(request, 'Votre mot de passe a été changé avec succès !')
        return redirect('profil', user_id=request.user.id)
    
    return render(request, 'accounts/changer_mot_de_passe.html')


# --- DÉSACTIVER COMPTE -------------------------------------------
@login_required
def desactiver_compte(request):
    if request.method == 'POST':
        user = request.user
        user.is_active = False
        user.save()
        logout(request)
        messages.success(request, 'Votre compte a été désactivé. Vous pouvez le réactiver en vous reconnectant.')
        return redirect('connexion')
    return redirect('profil', user_id=request.user.id)


# --- SUPPRIMER COMPTE -------------------------------------------
@login_required
def supprimer_compte(request):
    if request.method == 'POST':
        user = request.user
        logout(request)
        user.delete()
        messages.success(request, 'Votre compte a été supprimé définitivement.')
        return redirect('accueil')
    return redirect('profil', user_id=request.user.id)
