import streamlit as st
import random

st.title("🎯 Le Nombre Mystère")

# 1. On initialise la mémoire du site (pour ne pas oublier le nombre à chaque clic)
if "secret" not in st.session_state:
    st.session_state.maximum = 20
    st.session_state.secret = random.randint(1, 20)
    st.session_state.compteur = 0
    st.session_state.historique = []
    st.session_state.records = {20: None, 100: None, 1000: None}
    st.session_state.message = "Choisis un nombre et clique sur Valider !"

def changer_niveau(nouveau_max):
    st.session_state.maximum = nouveau_max
    st.session_state.secret = random.randint(1, nouveau_max)
    st.session_state.compteur = 0
    st.session_state.historique = []
    st.session_state.message = f"Nouvelle partie : devine entre 1 et {nouveau_max} !"

# 2. Les 3 boutons de difficulté côte à côte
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

# Affichage du record actuel
record_actuel = st.session_state.records[st.session_state.maximum]
if record_actuel:
    st.info(f"🏆 Record pour ce niveau : **{record_actuel} essais**")
else:
    st.info("🏆 Aucun record pour ce niveau")

# 3. Formulaire de jeu (permet d'appuyer sur la touche Entrée !)
with st.form("formulaire_jeu", clear_on_submit=True):
    essai = st.number_input(
        f"Entre un nombre entre 1 et {st.session_state.maximum} :",
        min_value=1,
        max_value=st.session_state.maximum,
        step=1
    )
    valider = st.form_submit_button("Valider")

# 4. Vérification du résultat
if valider:
    st.session_state.compteur += 1
    st.session_state.historique.append(str(essai))
    
    if essai < st.session_state.secret:
        st.session_state.message = f"⬆️ C'est **PLUS** que {essai} ! (Essais : {st.session_state.compteur})"
    elif essai > st.session_state.secret:
        st.session_state.message = f"⬇️ C'est **MOINS** que {essai} ! (Essais : {st.session_state.compteur})"
    else:
        st.balloons()  # Petite surprise visuelle quand tu gagnes !
        c = st.session_state.compteur
        m = st.session_state.maximum
        if st.session_state.records[m] is None or c < st.session_state.records[m]:
            st.session_state.records[m] = c
            st.session_state.message = f"🎉 NOUVEAU RECORD ! Trouvé ({essai}) en **{c} essais** !"
        else:
            st.session_state.message = f"🎉 GAGNÉ ! Trouvé ({essai}) en **{c} essais** !"

# 5. Affichage des indices et de l'historique
st.subheader(st.session_state.message)

if st.session_state.historique:
    st.caption("Essais précédents : " + ", ".join(st.session_state.historique))
