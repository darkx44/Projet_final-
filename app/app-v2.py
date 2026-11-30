import os
import sqlite3
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Projet Final — Scraping & Dashboard", layout="wide")

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR = os.path.dirname(BASE_DIR) if os.path.basename(BASE_DIR) == "app" else BASE_DIR

RAW_DIR = os.path.join(ROOT_DIR, "data", "raw")
PROCESSED_DIR = os.path.join(ROOT_DIR, "data", "processed")
DB_PATH = os.path.join(ROOT_DIR, "data", "database", "bulletins_climato.db")


KOBO_URL = "https://ee.kobotoolbox.org/x/NSC8DvQA"
GOOGLE_FORM_URL = "https://docs.google.com/forms/d/e/1FAIpQLSeSZxGpWu3xx_GWSiMALeEVrp61sHxZS2XHqZTK3GUgo7NuPg/viewform?usp=publish-editor"
VIDEO_URL = "https://drive.google.com/file/d/1LCOf2ZqlVQProxnx040h6Eivjfy3islw/view?usp=sharing"


def lire_csv(chemin):
    if os.path.exists(chemin):
        return pd.read_csv(chemin)
    return pd.DataFrame()


def lire_sqlite(chemin_db):
    if not os.path.exists(chemin_db):
        return pd.DataFrame()
    conn = sqlite3.connect(chemin_db)
    tables = [row[0] for row in conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()]
    df = pd.read_sql_query(f"SELECT * FROM {tables[0]}", conn) if tables else pd.DataFrame()
    conn.close()
    return df


st.title("Projet Final — Web Scraping & Dashboard")

# Liens vers les 2 formulaires et la vidéo
c1, c2, c3 = st.columns(3)
c1.link_button("Formulaire Kobo", "https://ee.kobotoolbox.org/x/NSC8DvQA", use_container_width=True)
c2.link_button("Google Forms", GOOGLE_FORM_URL, use_container_width=True)
c3.link_button("Vidéo présentation", VIDEO_URL, use_container_width=True)

st.divider()

# 3 boutons principaux
if "page" not in st.session_state:
    st.session_state.page = "scraping"

b1, b2, b3 = st.columns(3)
if b1.button("1. Collecte & Scraping", use_container_width=True):
    st.session_state.page = "scraping"
if b2.button("2. Données non nettoyées", use_container_width=True):
    st.session_state.page = "brut"
if b3.button("3. Dashboard (Nettoyées)", use_container_width=True):
    st.session_state.page = "dashboard"

st.divider()

# 1. COLLECTE & SCRAPING
if st.session_state.page == "scraping":
    st.subheader("1. Collecte & Scraping")
    choix = st.selectbox(
        "Source :",
        ["Dakar-Auto Voitures", "Dakar-Auto Motos", "Books", "Gaaraas", "Bulletins PDF (SQLite)"],
    )
    fichiers = {
        "Dakar-Auto Voitures": os.path.join(PROCESSED_DIR, "dakar_auto_voitures.csv"),
        "Dakar-Auto Motos": os.path.join(PROCESSED_DIR, "dakar_auto_motos.csv"),
        "Books": os.path.join(PROCESSED_DIR, "books.csv"),
        "Gaaraas": os.path.join(PROCESSED_DIR, "gaaraas.csv"),
    }
    df = lire_sqlite(DB_PATH) if choix == "Bulletins PDF (SQLite)" else lire_csv(fichiers[choix])
    st.write("Nombre de lignes :", len(df))
    st.dataframe(df, use_container_width=True)

# 2. DONNÉES NON NETTOYÉES
elif st.session_state.page == "brut":
    st.subheader("2. Données non nettoyées")
    fichiers_bruts = [f for f in os.listdir(RAW_DIR) if f.endswith(".csv")] if os.path.exists(RAW_DIR) else []
    if not fichiers_bruts:
        st.info("Aucun fichier CSV dans data/raw/")
    else:
        nom_fichier = st.selectbox("Fichier brut :", fichiers_bruts)
        chemin_brut = os.path.join(RAW_DIR, nom_fichier)
        df_brut = lire_csv(chemin_brut)

        with st.expander("Ajouter une ligne"):
            if not df_brut.empty:
                saisie = {col: st.text_input(col, key=f"add_{col}") for col in df_brut.columns}
                if st.button("Valider"):
                    df_brut = pd.concat([df_brut, pd.DataFrame([saisie])], ignore_index=True)
                    df_brut.to_csv(chemin_brut, index=False)
                    st.rerun()

        st.write("Nombre de lignes :", len(df_brut))
        st.dataframe(df_brut, use_container_width=True)

# 3. DASHBOARD (DONNÉES NETTOYÉES)
else:
    st.subheader("3. Dashboard — Données nettoyées")

    # Boutons supplémentaires dans le Dashboard
    if "vue_dash" not in st.session_state:
        st.session_state.vue_dash = "Global"

    d1, d2, d3 = st.columns(3)
    if d1.button("Vue Globale", use_container_width=True):
        st.session_state.vue_dash = "Global"
    if d2.button("Véhicules", use_container_width=True):
        st.session_state.vue_dash = "Véhicules"
    if d3.button("Climat & Livres", use_container_width=True):
        st.session_state.vue_dash = "Climat & Livres"

    df_voitures = lire_csv(os.path.join(PROCESSED_DIR, "dakar_auto_voitures.csv"))
    df_motos = lire_csv(os.path.join(PROCESSED_DIR, "dakar_auto_motos.csv"))
    df_books = lire_csv(os.path.join(PROCESSED_DIR, "books.csv"))
    df_gaaraas = lire_csv(os.path.join(PROCESSED_DIR, "gaaraas.csv"))
    df_climat = lire_sqlite(DB_PATH)

    if st.session_state.vue_dash == "Global":
        resume = pd.DataFrame({
            "Source": ["Voitures", "Motos", "Books", "Gaaraas", "Bulletins PDF"],
            "Lignes": [len(df_voitures), len(df_motos), len(df_books), len(df_gaaraas), len(df_climat)],
        }).set_index("Source")
        st.bar_chart(resume)
        df_all = lire_csv(os.path.join(PROCESSED_DIR, "donnees_nettoyees.csv"))
        st.dataframe(df_all, use_container_width=True)

    elif st.session_state.vue_dash == "Véhicules":
        df_veh = pd.concat([d for d in [df_voitures, df_motos, df_gaaraas] if not d.empty], ignore_index=True)
        if not df_veh.empty and "marque" in df_veh.columns:
            st.bar_chart(df_veh["marque"].value_counts().head(10))
        st.dataframe(df_veh, use_container_width=True)

    else:
        if not df_climat.empty and "station" in df_climat.columns:
            st.bar_chart(df_climat["station"].value_counts().head(10))
        st.dataframe(df_climat, use_container_width=True)
        if not df_books.empty:
            st.dataframe(df_books, use_container_width=True)
