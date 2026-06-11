/**
 * IFRI MentorLink - Logique de Matching (Frontend)
 * Ce script gère l'animation du scan de recherche et l'affichage dynamique des scores.
 */

document.addEventListener('DOMContentLoaded', function() {
    
    // === 1. GESTION DE L'ANIMATION DU SCAN (Sur la page accueil_matching.html) ===
    const matchingForm = document.querySelector('form[action="resultats_matching.html"]');
    
    if (matchingForm) {
        matchingForm.addEventListener('submit', function(event) {
            // On bloque la redirection immédiate pour laisser le temps à l'animation de se jouer
            event.preventDefault();
            
            // On récupère le conteneur du bouton pour l'animer
            const submitButton = matchingForm.querySelector('button[type="submit"]');
            const cardBody = matchingForm.parentElement;
            
            // Changement de style du bouton : il se met à clignoter/tourner
            submitButton.classList.add('position-relative');
            submitButton.style.animation = 'pulse 1s infinite alternate';
            
            // Création d'un conteneur pour les messages de chargement dynamiques
            const loaderStatus = document.createElement('div');
            loaderStatus.className = 'mt-4 fw-bold text-primary small';
            loaderStatus.id = 'loader-status';
            loaderStatus.innerText = 'Connexion à la base de données de l’IFRI...';
            
            // On ajoute le texte sous le bouton
            if (!document.getElementById('loader-status')) {
                submitButton.parentElement.appendChild(loaderStatus);
            }
            
            // Simulation des étapes de calcul de l'algorithme MentorLink
            const étapesId = [
                { temps: 1000, texte: 'Analyse de votre cursus et de vos disponibilités...' },
                { temps: 2200, texte: 'Calcul des scores d’affinité avec les mentors disponibles...' },
                { temps: 3400, texte: 'Génération de votre binôme idéal en cours...' }
            ];
            
            étapesId.forEach(étape => {
                setTimeout(() => {
                    loaderStatus.innerText = étape.texte;
                }, étape.temps);
            });
            
            // Une fois le faux scan terminé (après 4.5 secondes), on valide la redirection
            setTimeout(() => {
                // On soumet réellement le formulaire pour changer de page
                matchingForm.submit();
            }, 4500);
        });
    }

    // === 2. ANIMATION DES POURCENTAGES (Sur la page resultats_matching.html) ===
    const badgesCompatibilite = document.querySelectorAll('.compatibility-badge');
    
    if (badgesCompatibilite.length > 0) {
        badgesCompatibilite.forEach(badge => {
            // On extrait le texte (ex: "98% d'affinité") pour récupérer uniquement le nombre (98)
            const texteOriginal = badge.innerHTML;
            const matches = texteOriginal.match(/\d+/); // Trouve les chiffres dans le texte
            
            if (matches) {
                const scoreCible = parseInt(matches[0], 10);
                let scoreCourant = 0;
                
                // On crée un compteur fluide qui part de 0 jusqu'au score réel
                const compteurInterval = setInterval(() => {
                    if (scoreCourant >= scoreCible) {
                        clearInterval(compteurInterval);
                        // On remet le texte propre avec l'icône éclair d'Edura
                        badge.innerHTML = `<i class="bi bi-lightning-charge-fill"></i> ${scoreCible}% d'affinité`;
                    } else {
                        scoreCourant++;
                        badge.innerHTML = `<i class="bi bi-lightning-charge-fill"></i> ${scoreCourant}% d'affinité`;
                    }
                }, 15); // Vitesse de l'animation (15ms par incrémentation)
            }
        });
    }
});

/* Ajout d'une mini-animation CSS directement via le JS pour le bouton Éclair */
const styleNode = document.createElement('style');
styleNode.innerHTML = `
    @keyframes pulse {
        0% { transform: scale(1); box-shadow: 0 0 0 0 rgba(13, 110, 253, 0.4); }
        100% { transform: scale(1.08); box-shadow: 0 0 20px 10px rgba(13, 110, 253, 0); }
    }
`;
document.head.appendChild(styleNode);