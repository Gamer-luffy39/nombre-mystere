import streamlit as st
import random
import time
from supabase import create_client

st.set_page_config(page_title="Le Nombre Mystère", page_icon="🎯", layout="wide")

# 1. Connexion permanente à la base de données Supabase
@st.cache_resource
def init_supabase():
    url = st.secrets["SUPABASE_URL"]
    key = st.secrets["SUPABASE_KEY"]
    return create_client(url, key)

supabase = init_supabase()

# 2. Mémoire PERSONNELLE de la partie en cours
if "secret" not in st.session_state:
    st.session_state.maximum = 20
    st.session_state.secret = random.randint(1, 20)
    st.session_state.compteur = 0
    st.session_state.historique_nombres = []
    st.session_state.historique_affichage = []
    st.session_state.pseudo_valide = None
    st.session_state.partie_gagnee = False
    st.session_state.debut_chrono = None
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

# 3. Gestion du compte (Pseudo + Code PIN enregistrés dans Supabase)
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
        else:
            # On cherche le pseudo dans Supabase
            reponse = supabase.table("comptes").select("*").eq("pseudo_cle", cle).execute()
            if len(reponse.data) > 0:
                compte_existant = reponse.data[0]
                if compte_existant["pin"] == pin_saisi:
                    st.session_state.pseudo_valide = compte_existant["pseudo_affiche"]
                    st.session_state.message = ""
                    st.rerun()
                else:
                    st.error("❌ Ce pseudo existe déjà et le code PIN est incorrect !")
            else:
                # Nouveau compte : on l'enregistre pour toujours dans Supabase
                supabase.table("comptes").insert({
                    "pseudo_cle": cle,
                    "pseudo_affiche": nom,
                    "pin": pin_saisi
                }).execute()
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

# Options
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
                # On vérifie si le joueur a déjà un score dans Supabase pour ce mode et ce niveau
                rep_score = supabase.table("scores").select("*").eq("joueur", nom_joueur).eq("mode", categorie).eq("niveau", m).execute()
                
                if len(rep_score.data) == 0:
                    # Premier record enregistré dans Supabase
                    supabase.table("scores").insert({
                        "joueur": nom_joueur,
                        "mode": categorie,
                        "niveau": m,
                        "essais": c,
                        "temps_brut": temps_ecoule if mode_chrono else None,
                        "parcours": parcours_texte
                    }).execute()
                    st.session_state.message = f"🎉 BRAVO **{nom_joueur}** ! Trouvé ({essai}) en **{c} essais**{info_temps} !"
                else:
                    ancien = rep_score.data[0]
                    est_meilleur = (c < ancien["essais"]) or (mode_chrono and c == ancien["essais"] and temps_ecoule < ancien["temps_brut"])
                    
                    if est_meilleur:
                        supabase.table("scores").update({
                            "essais": c,
                            "temps_brut": temps_ecoule if mode_chrono else None,
                            "parcours": parcours_texte
                        }).eq("id", ancien["id"]).execute()
                        st.session_state.message = f"🔥 NOUVEAU RECORD PERSO **{nom_joueur}** ! **{c} essais**{info_temps} !"
                    else:
                        st.session_state.message = f"🎉 GAGNÉ **{nom_joueur}** ({c} essais{info_temps}) ! Ton record reste **{ancien['essais']} essais**."
            
            st.rerun()

if st.session_state.message != "":
    st.subheader(st.session_state.message)

if st.session_state.partie_gagnee:
    if st.button("🔄 Rejouer dans ce niveau", type="primary"):
        changer_niveau(st.session_state.maximum)
        st.rerun()

if st.session_state.historique_affichage:
    st.caption("Essais précédents : " + " | ".join(st.session_state.historique_affichage))

# --- BARRE LATÉRALE (SUR LE CÔTÉ) : DOUBLE CLASSEMENT DEPUIS SUPABASE ---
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
        # On récupère les scores depuis Supabase triés par essais (et temps si chrono)
        requete = supabase.table("scores").select("*").eq("mode", cle_mode).eq("niveau", niveau_max).order("essais")
        if cle_mode == "avec_chrono":
            requete = requete.order("temps_brut")
        donnees_scores = requete.limit(10).execute().data
        
        if len(donnees_scores) == 0:
            st.info("Aucun score dans ce mode pour l'instant.")
        else:
            tableau_propre = []
            for s in donnees_scores:
                ligne = {"Joueur": s["joueur"], "Essais": s["essais"], "Parcours": s["parcours"]}
