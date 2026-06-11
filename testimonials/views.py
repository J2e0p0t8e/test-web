from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Temoignage
from accounts.models import Utilisateur


# --- LISTE DES TÉMOIGNAGES ----------------------------------
def liste_temoignages(request):
    """Affiche tous les témoignages approuvés"""
    temoignages = Temoignage.objects.filter(
        statut=Temoignage.Statut.APPROUVE
    ).select_related('auteur', 'mentor').order_by('-date_creation')
    
    return render(request, 'testimonials/liste.html', {
        'temoignages': temoignages,
    })


# --- AJOUTER UN TÉMOIGNAGE ----------------------------------
@login_required
def ajouter_temoignage(request):
    """Permet à un utilisateur d'ajouter un témoignage"""
    from matching.models import DemandeRelation
    
    # Récupérer uniquement les mentors avec qui l'utilisateur a une relation acceptée
    relations_acceptees = DemandeRelation.objects.filter(
        mentore=request.user,
        statut=DemandeRelation.Statut.ACCEPTEE
    ).select_related('mentor')
    
    mentors_disponibles = [relation.mentor for relation in relations_acceptees]
    
    if request.method == 'POST':
        titre = request.POST.get('titre')
        contenu = request.POST.get('contenu')
        note = request.POST.get('note')
        mentor_id = request.POST.get('mentor')
        
        if not all([titre, contenu, note]):
            messages.error(request, 'Veuillez remplir tous les champs obligatoires.')
            return render(request, 'testimonials/formulaire.html', {'mentors': mentors_disponibles})
        
        # Vérifier que le mentor fait partie des relations acceptées
        mentor = None
        if mentor_id:
            mentor = Utilisateur.objects.filter(id=mentor_id).first()
            if mentor and mentor not in mentors_disponibles:
                messages.error(request, 'Vous ne pouvez témoigner que pour vos mentors actuels.')
                return render(request, 'testimonials/formulaire.html', {'mentors': mentors_disponibles})
        
        Temoignage.objects.create(
            auteur=request.user,
            mentor=mentor,
            titre=titre,
            contenu=contenu,
            note=int(note),
            statut=Temoignage.Statut.APPROUVE  # Approuvé automatiquement
        )
        
        messages.success(request, 'Témoignage publié avec succès !')
        return redirect('liste_temoignages')
    
    return render(request, 'testimonials/formulaire.html', {
        'mentors': mentors_disponibles,
    })

# Made with Bob
