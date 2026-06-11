+/**
 * IFRI MentorLink - Messagerie (Version Corrigée Stabilisée)
 * Assure la stabilité parfaite des aperçus à gauche et de l'historique à droite.
 */

document.addEventListener('DOMContentLoaded', function() {
    
    // Sélection des éléments de l'interface
    const chatForm = document.querySelector('form:has(input[name="texte_message"])');
    const chatHistory = document.querySelector('.chat-history');
    const messageInput = document.querySelector('input[name="texte_message"]');
    const sidebarContainer = document.querySelector('.chat-sidebar .flex-grow-1');
    
    // Éléments de l'en-tête (Zone droite)
    const chatHeaderName = document.querySelector('.chat-main .border-bottom h6');
    const chatHeaderAvatar = document.querySelector('.chat-main .border-bottom .fw-bold');
    const chatHeaderStatus = document.querySelector('.chat-main .border-bottom small');

    // Base de données fictive
    const discussionsFictives = {
        "Koffi AGOSSOU": {
            avatar: "KA",
            status: '<i class="bi bi-circle-fill me-1" style="font-size: 0.55rem;"></i> En ligne (Votre Mentor)',
            messages: [
                { type: 'received', texte: "Salut Jean ! J'ai bien vu ton profil suite au matching. C'est tout à fait dans mes cordes de t'épauler sur l'Architecture Logicielle et les Design Patterns. Tu bloques sur quoi en particulier ?" },
                { type: 'sent', texte: "Salut Koffi, merci pour ton retour rapide ! Je galère pas mal sur l'implémentation du pattern MVC et de la séparation des couches pour notre projet de fin d'année." },
                { type: 'received', texte: "Ça marche, c'est classique au début. Es-tu disponible ce jeudi après-midi au niveau de la salle informatique de l'IFRI pour qu'on regarde ça posément ?" },
                { type: 'sent', texte: "Super, on se capte jeudi ! J'amènerai mon PC. Merci encore !" }
            ],
            reponseAuto: "Bien reçu ! On peaufine tout ça jeudi à l'IFRI. N'oublie pas de revoir les bases de ton cours d'ici là. 😉"
        },
        "Marie SOGLO": {
            avatar: "MS",
            status: '<i class="bi bi-circle-fill text-muted me-1" style="font-size: 0.55rem;"></i> Absent (Votre Mentoré)',
            messages: [
                { type: 'received', texte: "Bonjour Jean, j'ai vu que tu excelles en Développement Web. Est-ce que tu pourrais m'aider sur un bug d'affichage avec Flexbox sur mon projet ?" },
                { type: 'sent', texte: "Salut Marie ! Oui bien sûr, Flexbox peut être capricieux. Envoie-moi ton bout de code ici." },
                { type: 'received', texte: "Je peux t'aider sur ton TP en échange si tu veux !" }
            ],
            reponseAuto: "Merci pour ton aide sur Flexbox, je t'envoie mon fichier d'ici ce soir ! 🙏"
        }
    };

    let discussionActive = "Koffi AGOSSOU";

    function scrollToBottom() {
        if (chatHistory) chatHistory.scrollTop = chatHistory.scrollHeight;
    }

    // FONCTION UNIQUE POUR METTRE À JOUR LA SIDEBAR SANS CASSER LE RESTE
    function mettreAJourApercuSidebar(nomContact, texteMessage, estUnEnvoi) {
        const contacts = document.querySelectorAll('.chat-contact-item');
        contacts.forEach(contact => {
            const nameEl = contact.querySelector('h6');
            if (nameEl && nameEl.innerText.trim() === nomContact) {
                const previewEl = contact.querySelector('p');
                if (previewEl) {
                    previewEl.innerText = estUnEnvoi ? `Vous : ${texteMessage}` : texteMessage;
                    
                    if (!estUnEnvoi && discussionActive !== nomContact) {
                        previewEl.classList.add('fw-bold', 'text-dark');
                    } else {
                        previewEl.classList.remove('fw-bold', 'text-dark');
                    }
                }
                // Remonter tranquillement le contact en haut de la pile
                sidebarContainer.prepend(contact);
            }
        });
    }

    // FONCTION POUR CHARGER LA DISCUSSION À DROITE
    function chargerDiscussion(nomContact) {
        discussionActive = nomContact;
        const donnees = discussionsFictives[nomContact];

        chatHeaderName.innerText = nomContact;
        chatHeaderAvatar.innerText = donnees.avatar;
        chatHeaderStatus.innerHTML = donnees.status;
        chatHistory.innerHTML = '';

        donnees.messages.forEach(msg => {
            const bulle = document.createElement('div');
            bulle.className = `msg-bubble msg-${msg.type}`;
            bulle.innerText = msg.texte;
            chatHistory.appendChild(bulle);
        });

        scrollToBottom();
    }

    // GESTIONNAIRE DE CLIC REFAIT PROPREMENT
    function gererClicContact(event) {
        const contactClique = event.currentTarget;
        const allContacts = document.querySelectorAll('.chat-contact-item');
        
        allContacts.forEach(c => c.classList.remove('active'));
        contactClique.classList.add('active');

        // Nettoyer les notifications
        const badgeNotification = contactClique.querySelector('.badge.bg-danger');
        if (badgeNotification) badgeNotification.remove();

        const previewEl = contactClique.querySelector('p');
        if (previewEl) previewEl.classList.remove('fw-bold', 'text-dark');

        const nomContact = contactClique.querySelector('h6').innerText.trim();
        chargerDiscussion(nomContact);
    }

    // INITIALISATION DES ÉCOUTEURS (DÉLÉGATION D'ÉVÉNEMENT STABLE)
    function initialiserContacts() {
        const contacts = document.querySelectorAll('.chat-contact-item');
        contacts.forEach(contact => {
            contact.removeEventListener('click', gererClicContact); // Sécurité anti-doublon
            contact.addEventListener('click', gererClicContact);
        });
    }

    // ÉCOUTEUR SUR LA SOUMISSION DU FORMULAIRE
    if (chatForm && chatHistory && messageInput) {
        chatForm.addEventListener('submit', function(event) {
            event.preventDefault();
            
            const messageText = messageInput.value.trim();
            if (messageText === '') return;
            
            // 1. Ajouter le message à droite
            const newBubble = document.createElement('div');
            newBubble.className = 'msg-bubble msg-sent';
            newBubble.innerText = messageText;
            chatHistory.appendChild(newBubble);
            
            // 2. Sauvegarder dans l'historique
            discussionsFictives[discussionActive].messages.push({ type: 'sent', texte: messageText });
            
            // 3. Mettre à jour l'aperçu à gauche tranquillement
            mettreAJourApercuSidebar(discussionActive, messageText, true);
            
            messageInput.value = '';
            scrollToBottom();
            
            // 4. Réponse automatique simulée
            setTimeout(() => {
                const reponseTexte = discussionsFictives[discussionActive].reponseAuto;
                
                discussionsFictives[discussionActive].messages.push({ type: 'received', texte: reponseTexte });
                
                mettreAJourApercuSidebar(discussionActive, reponseTexte, false);
                
                if (chatHeaderName.innerText === discussionActive) {
                    const responseBubble = document.createElement('div');
                    responseBubble.className = 'msg-bubble msg-received';
                    responseBubble.innerText = reponseTexte;
                    chatHistory.appendChild(responseBubble);
                    scrollToBottom();
                }
            }, 2000);
        });
    }

    // Lancement initial
    initialiserContacts();
    scrollToBottom();

    // Surveiller les changements dans la structure de la sidebar pour réassigner proprement les clics si nécessaire
    const observer = new MutationObserver(initialiserContacts);
    observer.observe(sidebarContainer, { childList: true });
});