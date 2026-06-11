"""
Algorithme de matching pour IFRI MentorLink
Calcule un score de compatibilité entre utilisateurs basé sur :
- Compétences complémentaires (forces vs lacunes)
- Disponibilités communes
- Filière et niveau
"""

from django.db.models import Q
from accounts.models import Utilisateur, UserCompetence, Disponibilite


def calculer_score_competences(cible, candidat):
    """
    Calcule le score basé sur les compétences complémentaires.
    Retourne un score entre 0 et 100.
    """
    # Récupérer les lacunes de la cible
    lacunes_cible = set(
        UserCompetence.objects.filter(
            utilisateur=cible,
            type_competence='lacune'
        ).values_list('competence_id', flat=True)
    )
    
    # Récupérer les forces du candidat
    forces_candidat = set(
        UserCompetence.objects.filter(
            utilisateur=candidat,
            type_competence='force'
        ).values_list('competence_id', flat=True)
    )
    
    # Calculer l'intersection (compétences en commun)
    competences_communes = lacunes_cible & forces_candidat
    
    if not lacunes_cible:
        return 0
    
    # Score proportionnel au nombre de compétences communes
    score = (len(competences_communes) / len(lacunes_cible)) * 100
    return min(score, 100)


def calculer_score_disponibilites(cible, candidat):
    """
    Calcule le score basé sur les disponibilités communes.
    Retourne un score entre 0 et 100.
    """
    dispos_cible = Disponibilite.objects.filter(utilisateur=cible)
    dispos_candidat = Disponibilite.objects.filter(utilisateur=candidat)
    
    if not dispos_cible.exists() or not dispos_candidat.exists():
        return 50  # Score neutre si pas de disponibilités
    
    jours_cible = set(dispos_cible.values_list('jour', flat=True))
    jours_candidat = set(dispos_candidat.values_list('jour', flat=True))
    
    jours_communs = jours_cible & jours_candidat
    
    if not jours_cible:
        return 50
    
    score = (len(jours_communs) / len(jours_cible)) * 100
    return min(score, 100)


def calculer_score_filiere(cible, candidat):
    """
    Calcule le score basé sur la filière.
    Même filière = bonus de 20 points.
    """
    if cible.filiere and candidat.filiere:
        return 20 if cible.filiere == candidat.filiere else 0
    return 10  # Score neutre si filière non renseignée


def calculer_score_niveau(cible, candidat):
    """
    Calcule le score basé sur le niveau.
    Le mentor devrait idéalement être d'un niveau supérieur.
    """
    niveaux_ordre = {'L1': 1, 'L2': 2, 'L3': 3}
    
    if not cible.niveau or not candidat.niveau:
        return 10  # Score neutre
    
    niveau_cible = niveaux_ordre.get(cible.niveau, 0)
    niveau_candidat = niveaux_ordre.get(candidat.niveau, 0)
    
    # Le candidat (mentor potentiel) devrait être d'un niveau égal ou supérieur
    if niveau_candidat >= niveau_cible:
        diff = niveau_candidat - niveau_cible
        return 20 if diff == 1 else (15 if diff == 2 else 10)
    else:
        return 5  # Pénalité si niveau inférieur


def calculer_score_global(cible, candidat):
    """
    Calcule le score global de compatibilité entre deux utilisateurs.
    Pondération :
    - Compétences : 50%
    - Disponibilités : 30%
    - Filière : 10%
    - Niveau : 10%
    """
    score_competences = calculer_score_competences(cible, candidat)
    score_disponibilites = calculer_score_disponibilites(cible, candidat)
    score_filiere = calculer_score_filiere(cible, candidat)
    score_niveau = calculer_score_niveau(cible, candidat)
    
    # Pondération
    score_global = (
        score_competences * 0.50 +
        score_disponibilites * 0.30 +
        score_filiere * 0.10 +
        score_niveau * 0.10
    )
    
    return round(score_global, 2)


def trier_matchs(cible, liste_utilisateurs=None):
    """
    Trie une liste d'utilisateurs par score de compatibilité avec la cible.
    
    Args:
        cible: L'utilisateur pour lequel on cherche des matchs
        liste_utilisateurs: Liste d'utilisateurs à évaluer (optionnel)
        
    Returns:
        Liste de tuples (utilisateur, score) triée par score décroissant
    """
    if liste_utilisateurs is None:
        # Par défaut, considérer tous les utilisateurs sauf la cible
        liste_utilisateurs = Utilisateur.objects.exclude(id=cible.id).filter(is_active=True)
    
    resultats = []
    
    for candidat in liste_utilisateurs:
        score = calculer_score_global(cible, candidat)
        resultats.append({
            'utilisateur': candidat,
            'score': score,
            'details': {
                'competences': calculer_score_competences(cible, candidat),
                'disponibilites': calculer_score_disponibilites(cible, candidat),
                'filiere': calculer_score_filiere(cible, candidat),
                'niveau': calculer_score_niveau(cible, candidat),
            }
        })
    
    # Trier par score décroissant
    resultats.sort(key=lambda x: x['score'], reverse=True)
    
    return resultats


def trouver_mentors_pour_competence(mentore, competence_id, limit=10):
    """
    Trouve les meilleurs mentors pour une compétence spécifique.
    
    Args:
        mentore: L'utilisateur cherchant un mentor
        competence_id: ID de la compétence recherchée
        limit: Nombre maximum de résultats
        
    Returns:
        Liste des meilleurs mentors triés par score
    """
    # Trouver les utilisateurs ayant cette compétence en force
    mentors_potentiels = Utilisateur.objects.filter(
        competences__competence_id=competence_id,
        competences__type_competence='force',
        is_active=True
    ).exclude(id=mentore.id).distinct()
    
    resultats = trier_matchs(mentore, mentors_potentiels)
    
    return resultats[:limit]

# Made with Bob
