import streamlit as st
from google import genai
from google.genai import types
from PIL import Image
import os

st.set_page_config(page_title="Correcteur OTP - L3", page_icon="⚙️", layout="centered")
st.title("⚙️ Correcteur OTP - L3 Mécanique")

with st.expander("🔑 Configuration (Clé API & Cours)", expanded=True):
    api_key = st.text_input("Clé API Google Gemini (AIza...)", type="password")
    modele = st.selectbox("Modèle Gemini", ["gemini-3.5-flash-lite", "gemini-3.5-flash-preview", "gemini-2.5-pro"])
    if os.path.exists("cours_otp.pdf"):
        st.success("✅ Cours 'cours_otp.pdf' chargé !")
    else:
        st.error("❌ Fichier 'cours_otp.pdf' introuvable dans ce dossier.")

tab1, tab2 = st.tabs(["📸 Prendre une photo", "🖼️ Importer une image"])
image_exercice = None

with tab1:
    photo = st.camera_input("Photographier l'exercice et ses schémas")
    if photo:
        image_exercice = Image.open(photo)

with tab2:
    fichier_img = st.file_uploader("Choisir une photo de l'exercice", type=["png", "jpg", "jpeg", "webp"])
    if fichier_img:
        image_exercice = Image.open(fichier_img)
        st.image(image_exercice, caption="Aperçu de l'exercice", use_container_width=True)

texte_exercice = st.text_area("Énoncé ou précisions (ex: 'Traiter la question 2') :", height=120)

if st.button("🚀 Résoudre l'exercice", type="primary", use_container_width=True):
    if not api_key:
        st.warning("Renseignez votre clé API Google Gemini en haut.")
    elif not os.path.exists("cours_otp.pdf"):
        st.error("Placez 'cours_otp.pdf' dans le dossier assistant-otp sur le Bureau.")
    elif not image_exercice and not texte_exercice.strip():
        st.warning("Prenez une photo, importez une image ou écrivez un énoncé.")
    else:
        with st.spinner("Analyse des schémas et du cours en cours..."):
            try:
                client = genai.Client(api_key=api_key)
                with open("cours_otp.pdf", "rb") as f:
                    pdf_bytes = f.read()

                consigne = (
                    "Tu es un professeur de génie mécanique (L3) spécialisé en Organes de Transmission de Puissance (OTP). "
                    "Analyse attentivement la photo/image de l'exercice (schémas d'engrenages, arbres, roulements, poulies, cotes) "
                    "et le texte fourni. Résous l'exercice en te basant STRICTEMENT sur les formules, notations et méthodes "
                    "du document PDF de cours joint. Cite les pages du cours utilisées. "
                    "Structure clairement : 1. Données et analyse des figures, 2. Hypothèses, "
                    "3. Formules littérales du cours (en LaTeX), 4. Application numérique détaillée, 5. Conclusion.\n\n"
                    f"Précisions de l'étudiant : {texte_exercice}"
                )

                contenu = [types.Part.from_bytes(data=pdf_bytes, mime_type="application/pdf"), consigne]
                if image_exercice:
                    contenu.append(image_exercice)

                reponse = client.models.generate_content(model=modele, contents=contenu)
                st.markdown("---")
                st.markdown("### 📝 Correction détaillée")
                st.markdown(reponse.text)
            except Exception as e:
                st.error(f"Erreur : {e}")
