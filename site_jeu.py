import streamlit as st
import random

st.title("🎯 Le Nombre Mystère")

# 1. Mémoire PARTAGÉE entre tous les joueurs connectés au site
@st.cache_resource
def obtenir_classements():
    return {20: [], 100: [], 1000: []}

classements = obtenir_classements()

# 2. Mémoire PERSONNELLE de chaque joueur
if "secret" not in st.session_state:
    st.session_state.maximum = 20
    st.session_state.secret = random.randint(1, 20)
    st.session_state.compteur = 0
    st.session_state.historique = []
    st.session_state.message = "Entre ton pseudo, choisis un nombre et clique sur Valider !"

def changer_niveau(nouveau_max):
    st.session_state.maximum = nouveau_max
    st.session_state.secret = random.randint(1, nouveau_max)
    st.session_state.compteur = 0
    st.session_state.historique = []
    st.session_state.message = f"Nouvelle partie : devine entre 1 et {nouveau_max} !"

# 3. Case pour entrer le pseudonyme
pseudo = st.text_input("👤 Ton pseudonyme :", placeholder="Écris ton pseudo ici...")

# 4. Les 3 boutons de difficulté
col1, col2, col3 = st.columns(3)
with col1:
    if st.button("Facile (20)", use_container_width=True):
        changer_niveau(20)
with col2:
    if st.button("Moyen (100)", use_container_width=True):
        changer_niveau(100)
with col3:
    if st.button("Difficile (1000)", use_container_width=True):
        changer_niveau(1000)

# 5. Formulaire de jeu
with st.form("formulaire_jeu", clear_on_submit=True):
    essai = st.number_input(
        f"Entre un nombre entre 1 et {st.session_state.maximum} :",
        min_value=1,
        max_value=st.session_state.maximum,
        step=1
    )
    valider = st.form_submit_button("Valider")

# 6. Vérification du résultat
if valider:
    nom_joueur = pseudo.strip()
    if nom_joueur == "":
        st.warning("⚠️ Entre d'abord un pseudonyme tout en haut pour jouer !")
    else:
        st.session_state.compteur += 1
        st.session_state.historique.append(str(essai))
        
        if essai < st.session_state.secret:
            st.session_state.message = f"⬆️ C'est **PLUS** que {essai} ! (Essais : {st.session_state.compteur})"
        elif essai > st.session_state.secret:
            st.session_state.message = f"⬇️ C'est **MOINS** que {essai} ! (Essais : {st.session_state.compteur})"
        else:
            st.balloons()
            c = st.session_state.compteur
            m = st.session_state.maximum
            
            # NOUVEAU : on cherche si le joueur existe déjà dans le classement de ce niveau
            joueur_trouve = None
            for ligne in classements[m]:
                if ligne["Joueur"].lower() == nom_joueur.lower():
                    joueur_trouve = ligne
                    break
            
            if joueur_trouve is None:
                # Première victoire de ce joueur : on l'ajoute
                classements[m].append({"Joueur": nom_joueur, "Essais": c})
                st.session_state.message = f"🎉 BRAVO **{nom_joueur}** ! Trouvé ({essai}) en **{c} essais** !"
            elif c < joueur_trouve["Essais"]:
                # Il a battu son propre record : on met à jour son score !
                joueur_trouve["Essais"] = c
                joueur_trouve["Joueur"] = nom_joueur
                st.session_state.message = f"🔥 NOUVEAU RECORD PERSO **{nom_joueur}** ! Trouvé en **{c} essais** !"
            else:
                # Il a fait moins bien (ou égal) que son record : on garde son ancien meilleur score
                st.session_state.message = f"🎉 GAGNÉ **{nom_joueur}** ({c} essais) ! Ton record reste **{joueur_trouve['Essais']} essais**."
            
            # On retrie le classement du plus petit nombre d'essais au plus grand
            classements[m].sort(key=lambda x: x["Essais"])

st.subheader(st.session_state.message)

if st.session_state.historique:
    st.caption("Essais précédents : " + ", ".join(st.session_state.historique))

# 7. Affichage du tableau de classement du niveau actuel
st.divider()
st.subheader(f"🏆 Classement - Niveau {st.session_state.maximum}")

scores_niveau = classements[st.session_state.maximum]
if len(scores_niveau) == 0:
    st.write("Aucun score enregistré pour l'instant. Sois le premier !")
else:
    st.table(scores_niveau[:10])
