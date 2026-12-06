import streamlit as st
import random
import time  # Nouveau module intégré à Python pour mesurer le temps

st.set_page_config(page_title="Le Nombre Mystère", page_icon="🎯", layout="wide")

# 1. Mémoire PARTAGÉE : deux classements séparés ("sans_chrono" et "avec_chrono")
@st.cache_resource
def obtenir_donnees_partagees():
    return {
        "classements": {
            "sans_chrono": {20: [], 100: [], 1000: []},
            "avec_chrono": {20: [], 100: [], 1000: []}
        },
        "comptes": {}
    }

donnees = obtenir_donnees_partagees()
classements = donnees["classements"]
comptes = donnees["comptes"]

# 2. Mémoire PERSONNELLE de chaque joueur
if "secret" not in st.session_state:
    st.session_state.maximum = 20
    st.session_state.secret = random.randint(1, 20)
    st.session_state.compteur = 0
    st.session_state.historique_nombres = []
    st.session_state.historique_affichage = []
    st.session_state.pseudo_valide = None
    st.session_state.partie_gagnee = False
    st.session_state.debut_chrono = None  # Enregistre l'heure exacte du 1er coup
    st.session_state.message = "Connecte-toi en haut, choisis un nombre et clique sur Valider !"

def changer_niveau(nouveau_max):
    st.session_state.maximum = nouveau_max
    st.session_state.secret = random.randint(1, nouveau_max)
    st.session_state.compteur = 0
    st.session_state.historique_nombres = []
    st.session_state.historique_affichage = []
    st.session_state.partie_gagnee = False
    st.session_state.debut_chrono = None
    if st.session_state.pseudo_valide is not None:
        st.session_state.message = ""
    else:
        st.session_state.message = "Connecte-toi en haut, choisis un nombre et clique sur Valider !"

# --- ZONE PRINCIPALE (AU CENTRE) : LE JEU ---
st.title("🎯 Le Nombre Mystère")

# 3. Gestion du compte (Pseudo + Code PIN)
if st.session_state.pseudo_valide is None:
    col_pseudo, col_pin, col_conn = st.columns([2, 1, 1])
    with col_pseudo:
        pseudo_saisi = st.text_input("👤 Pseudonyme :", placeholder="Ton pseudo...")
    with col_pin:
        pin_saisi = st.text_input("🔑 Code PIN (4 chiffres) :", type="password", max_chars=4, placeholder="Ex: 1234")
    with col_conn:
        st.write("")
        st.write("")
        bouton_connexion = st.button("Se connecter / Créer", use_container_width=True)
        
    if bouton_connexion:
        nom = pseudo_saisi.strip()
        cle = nom.lower()
        
        if nom == "":
            st.warning("⚠️ Entre un pseudonyme !")
        elif not pin_saisi.isdigit() or len(pin_saisi) != 4:
            st.warning("⚠️ Le code PIN doit contenir exactement 4 chiffres !")
        elif cle in comptes:
            if comptes[cle] == pin_saisi:
                st.session_state.pseudo_valide = nom
                st.session_state.message = ""
                st.rerun()
            else:
                st.error("❌ Ce pseudo existe déjà et le code PIN est incorrect !")
        else:
            comptes[cle] = pin_saisi
            st.session_state.pseudo_valide = nom
            st.session_state.message = ""
            st.rerun()
else:
    col_info, col_btn = st.columns([3, 1])
    with col_info:
        st.success(f"👤 Connecté en tant que **{st.session_state.pseudo_valide}**")
    with col_btn:
        if st.button("🔄 Changer de joueur", use_container_width=True):
            st.session_state.pseudo_valide = None
            changer_niveau(st.session_state.maximum)
            st.rerun()

# Options : Score public ET Mode Chronomètre (bloqué une fois la partie commencée pour éviter la triche)
col_opt1, col_opt2 = st.columns(2)
with col_opt1:
    score_public = st.checkbox("🌍 Rendre mon score public", value=True)
with col_opt2:
    mode_chrono = st.checkbox(
        "⏱️ Activer le chronomètre",
        value=False,
        disabled=(st.session_state.compteur > 0 and not st.session_state.partie_gagnee)
    )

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

# 6. Vérification du jeu
if valider:
    if st.session_state.pseudo_valide is None:
        st.warning("⚠️ Connecte-toi d'abord tout en haut avec un pseudo et un code PIN !")
    elif essai in st.session_state.historique_nombres:
        st.warning(f"⚠️ Tu as déjà essayé le nombre **{essai}** ! Cet essai n'est pas compté.")
    else:
        # Démarrage du chronomètre au tout premier essai valide
        if st.session_state.compteur == 0:
            st.session_state.debut_chrono = time.time()
            
        nom_joueur = st.session_state.pseudo_valide
        st.session_state.compteur += 1
        st.session_state.historique_nombres.append(essai)
        temps_ecoule = round(time.time() - st.session_state.debut_chrono, 2)
        info_temps = f" | ⏱️ {temps_ecoule}s" if mode_chrono else ""
        
        if essai < st.session_state.secret:
            st.session_state.historique_affichage.append(f"{essai} ⬆️")
            st.session_state.message = f"⬆️ C'est **PLUS** que {essai} ! (Essais : {st.session_state.compteur}{info_temps})"
        elif essai > st.session_state.secret:
            st.session_state.historique_affichage.append(f"{essai} ⬇️")
            st.session_state.message = f"⬇️ C'est **MOINS** que {essai} ! (Essais : {st.session_state.compteur}{info_temps})"
        else:
            st.balloons()
            st.session_state.partie_gagnee = True
            st.session_state.historique_affichage.append(f"{essai} 🎯")
            parcours_texte = " → ".join(st.session_state.historique_affichage)
            
            c = st.session_state.compteur
            m = st.session_state.maximum
            categorie = "avec_chrono" if mode_chrono else "sans_chrono"
            
            if not score_public:
                st.session_state.message = f"🔒 BRAVO **{nom_joueur}** ! Trouvé ({essai}) en **{c} essais**{info_temps} (Score privé)."
            else:
                liste_scores = classements[categorie][m]
                joueur_trouve = None
                for ligne in liste_scores:
                    if ligne["Joueur"].lower() == nom_joueur.lower():
                        joueur_trouve = ligne
                        break
                
                # Vérifie si le nouveau score bat l'ancien (moins d'essais, ou même essais mais plus rapide en mode chrono)
                est_meilleur = False
                if joueur_trouve is None:
                    est_meilleur = True
                elif c < joueur_trouve["Essais"]:
                    est_meilleur = True
                elif mode_chrono and c == joueur_trouve["Essais"] and temps_ecoule < joueur_trouve["Temps_brut"]:
                    est_meilleur = True

                if joueur_trouve is None:
                    nouvelle_ligne = {"Joueur": nom_joueur, "Essais": c, "Parcours": parcours_texte}
                    if mode_chrono:
                        nouvelle_ligne["Temps"] = f"{temps_ecoule} s"
                        nouvelle_ligne["Temps_brut"] = temps_ecoule
                    liste_scores.append(nouvelle_ligne)
                    st.session_state.message = f"🎉 BRAVO **{nom_joueur}** ! Trouvé ({essai}) en **{c} essais**{info_temps} !"
                elif est_meilleur:
                    joueur_trouve["Essais"] = c
                    joueur_trouve["Parcours"] = parcours_texte
                    if mode_chrono:
                        joueur_trouve["Temps"] = f"{temps_ecoule} s"
                        joueur_trouve["Temps_brut"] = temps_ecoule
                    st.session_state.message = f"🔥 NOUVEAU RECORD PERSO **{nom_joueur}** ! **{c} essais**{info_temps} !"
                else:
                    st.session_state.message = f"🎉 GAGNÉ **{nom_joueur}** ({c} essais{info_temps}) ! Ton record reste **{joueur_trouve['Essais']} essais**."
                
                # Tri du classement : par essais d'abord, puis par temps le plus rapide si mode chrono
                if mode_chrono:
                    liste_scores.sort(key=lambda x: (x["Essais"], x["Temps_brut"]))
                else:
                    liste_scores.sort(key=lambda x: x["Essais"])
            
            st.rerun()

if st.session_state.message != "":
    st.subheader(st.session_state.message)

if st.session_state.partie_gagnee:
    if st.button("🔄 Rejouer dans ce niveau", type="primary"):
        changer_niveau(st.session_state.maximum)
        st.rerun()

if st.session_state.historique_affichage:
    st.caption("Essais précédents : " + " | ".join(st.session_state.historique_affichage))

# --- BARRE LATÉRALE (SUR LE CÔTÉ) : DOUBLE CLASSEMENT ---
with st.sidebar:
    st.header("🏆 Classements")
    
    choix_mode = st.radio(
        "Mode de classement :",
        ["🕊️ Sans chronomètre", "⏱️ Avec chronomètre"],
        horizontal=True
    )
    cle_mode = "avec_chrono" if "Avec" in choix_mode else "sans_chrono"
    
    onglet_facile, onglet_moyen, onglet_difficile = st.tabs(["Facile", "Moyen", "Difficile"])
    
    def afficher_tableau(niveau_max):
        scores = classements[cle_mode][niveau_max]
        if len(scores) == 0:
            st.info("Aucun score dans ce mode pour l'instant.")
        else:
            affichage_propre = [{k: v for k, v in s.items() if k != "Temps_brut"} for s in scores[:10]]
            st.table(affichage_propre)

    with onglet_facile:
        afficher_tableau(20)
    with onglet_moyen:
        afficher_tableau(100)
    with onglet_difficile:
        afficher_tableau(1000)
