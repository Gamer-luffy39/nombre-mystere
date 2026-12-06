import streamlit as st
import random

st.title("🎯 Le Nombre Mystère")

# 1. Mémoire PARTAGÉE entre tous les joueurs connectés au site
@st.cache_resource
def obtenir_classements():
    # Un classement (liste) pour chaque niveau : 20, 100 et 1000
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
    if pseudo.strip() == "":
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
            
            # On ajoute le score du joueur dans le classement partagé
            classements[m].append({"Joueur": pseudo.strip(), "Essais": c})
            # On trie du plus petit nombre d'essais au plus grand
            classements[m].sort(key=lambda x: x["Essais"])
            
            st.session_state.message = f"🎉 BRAVO **{pseudo}** ! Trouvé ({essai}) en **{c} essais** !"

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
    # On affiche le Top 10 sous forme de joli tableau
    st.table(scores_niveau[:10])
