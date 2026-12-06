import streamlit as st
import random

st.set_page_config(page_title="Le Nombre Mystère", page_icon="🎯", layout="wide")

# 1. Mémoire PARTAGÉE entre tous les joueurs connectés au site
@st.cache_resource
def obtenir_donnees_partagees():
    return {
        "classements": {20: [], 100: [], 1000: []},
        "pseudos_pris": set()
    }

donnees = obtenir_donnees_partagees()
classements = donnees["classements"]
pseudos_pris = donnees["pseudos_pris"]

# 2. Mémoire PERSONNELLE de chaque joueur
if "secret" not in st.session_state:
    st.session_state.maximum = 20
    st.session_state.secret = random.randint(1, 20)
    st.session_state.compteur = 0
    st.session_state.historique = []
    st.session_state.pseudo_valide = None
    st.session_state.partie_gagnee = False
    st.session_state.message = "Entre ton pseudo, choisis un nombre et clique sur Valider !"

def changer_niveau(nouveau_max):
    st.session_state.maximum = nouveau_max
    st.session_state.secret = random.randint(1, nouveau_max)
    st.session_state.compteur = 0
    st.session_state.historique = []
    st.session_state.partie_gagnee = False
    if st.session_state.pseudo_valide is not None:
        st.session_state.message = ""
    else:
        st.session_state.message = "Entre ton pseudo, choisis un nombre et clique sur Valider !"

# --- ZONE PRINCIPALE (AU CENTRE) : LE JEU ---
st.title("🎯 Le Nombre Mystère")

# 3. Gestion du pseudonyme + Bouton "Changer de joueur"
if st.session_state.pseudo_valide is None:
    pseudo_saisi = st.text_input("👤 Choisis un pseudonyme unique :", placeholder="Écris ton pseudo ici...")
else:
    col_info, col_btn = st.columns([3, 1])
    with col_info:
        st.success(f"👤 Connecté en tant que **{st.session_state.pseudo_valide}**")
    with col_btn:
        if st.button("🔄 Changer de joueur", use_container_width=True):
            st.session_state.pseudo_valide = None
            changer_niveau(st.session_state.maximum)
            st.rerun()
    pseudo_saisi = st.session_state.pseudo_valide

score_public = st.checkbox("🌍 Rendre mon score public (visible dans le classement)", value=True)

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

# 6. Vérification du pseudo, des doublons et du résultat
if valider:
    nom_joueur = pseudo_saisi.strip()
    
    if st.session_state.pseudo_valide is None:
        if nom_joueur == "":
            st.warning("⚠️ Entre d'abord un pseudonyme tout en haut pour jouer !")
            st.stop()
        elif nom_joueur.lower() in pseudos_pris:
            st.error(f"❌ Le pseudo **{nom_joueur}** est déjà pris par un autre joueur ! Choisis-en un autre.")
            st.stop()
        else:
            pseudos_pris.add(nom_joueur.lower())
            st.session_state.pseudo_valide = nom_joueur
            st.session_state.message = ""

    if str(essai) in st.session_state.historique:
        st.warning(f"⚠️ Tu as déjà essayé le nombre **{essai}** ! Cet essai n'est pas compté.")
    else:
        st.session_state.compteur += 1
        st.session_state.historique.append(str(essai))
        
        if essai < st.session_state.secret:
            st.session_state.message = f"⬆️ C'est **PLUS** que {essai} ! (Essais : {st.session_state.compteur})"
        elif essai > st.session_state.secret:
            st.session_state.message = f"⬇️ C'est **MOINS** que {essai} ! (Essais : {st.session_state.compteur})"
        else:
            st.balloons()
            st.session_state.partie_gagnee = True
            c = st.session_state.compteur
            m = st.session_state.maximum
            
            if not score_public:
                st.session_state.message = f"🔒 BRAVO **{nom_joueur}** ! Trouvé ({essai}) en **{c} essais** (Score privé)."
            else:
                joueur_trouve = None
                for ligne in classements[m]:
                    if ligne["Joueur"].lower() == nom_joueur.lower():
                        joueur_trouve = ligne
                        break
                
                if joueur_trouve is None:
                    classements[m].append({"Joueur": nom_joueur, "Essais": c})
                    st.session_state.message = f"🎉 BRAVO **{nom_joueur}** ! Trouvé ({essai}) en **{c} essais** !"
                elif c < joueur_trouve["Essais"]:
                    joueur_trouve["Essais"] = c
                    st.session_state.message = f"🔥 NOUVEAU RECORD PERSO **{nom_joueur}** ! Trouvé en **{c} essais** !"
                else:
                    st.session_state.message = f"🎉 GAGNÉ **{nom_joueur}** ({c} essais) ! Ton record reste **{joueur_trouve['Essais']} essais**."
                
                classements[m].sort(key=lambda x: x["Essais"])
            
            st.rerun()

# Affichage du message et du bouton Rejouer en cas de victoire
if st.session_state.message != "":
    st.subheader(st.session_state.message)

if st.session_state.partie_gagnee:
    if st.button("🔄 Rejouer dans ce niveau", type="primary"):
        changer_niveau(st.session_state.maximum)
        st.rerun()

if st.session_state.historique:
    st.caption("Essais précédents : " + ", ".join(st.session_state.historique))

# --- BARRE LATÉRALE (SUR LE CÔTÉ) : LES CLASSEMENTS ---
with st.sidebar:
    st.header("🏆 Classements")
    onglet_facile, onglet_moyen, onglet_difficile = st.tabs(["Facile", "Moyen", "Difficile"])
    
    def afficher_tableau(niveau_max):
        scores = classements[niveau_max]
        if len(scores) == 0:
            st.info("Aucun score public pour l'instant.")
        else:
            st.table(scores[:10])

    with onglet_facile:
        afficher_tableau(20)
    with onglet_moyen:
        afficher_tableau(100)
    with onglet_difficile:
        afficher_tableau(1000)
