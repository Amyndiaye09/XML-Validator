import streamlit as st
from lxml import etree, isoschematron
from io import BytesIO
from datetime import datetime

# ==========================================
# 1. CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="XML Validator",
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# ==========================================
# 2. STYLE - INTERFACE MINIMALISTE
# ==========================================

st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@400;500;600;700&display=swap');

    :root {
        --blue-900: #0B2A5B;
        --blue-700: #1250B0;
        --blue-600: #1A63D6;
        --blue-500: #2F7BEA;
        --blue-200: #BCD4F7;
        --blue-100: #DCE9FB;
        --blue-50:  #EEF4FD;
        --white:    #FFFFFF;
        --black:    #000000;
    }

    html, body, [class*="css"] {
        font-family: "IBM Plex Sans", "Segoe UI", sans-serif;
    }
    .stApp {
        background: var(--blue-50);
        color: var(--black);
    }
    .block-container {
        max-width: 1050px;
        padding-top: 2rem;
        padding-bottom: 2.5rem;
    }

    /* Texte noir partout */
    h1, h2, h3, h4, h5, p, label, span, li,
    .stMarkdown, .stCaption, [data-testid="stCaptionContainer"],
    [data-testid="stWidgetLabel"] p {
        color: var(--black) !important;
    }
    h1, h2, h3, h4 {
        font-weight: 600;
        letter-spacing: 0;
    }
    h3 {
        border-left: 4px solid var(--blue-600);
        padding-left: 0.7rem;
    }

    /* En-tête */
    .app-header {
        background: var(--white);
        border: 1px solid var(--blue-200);
        border-top: 6px solid var(--blue-600);
        border-radius: 10px;
        padding: 1.6rem 1.8rem;
    }
    .app-eyebrow {
        color: var(--blue-700) !important;
        font-size: 0.9rem;
        font-weight: 600;
        margin-bottom: 0.3rem;
    }
    .app-title {
        color: var(--black) !important;
        font-size: 2.4rem;
        font-weight: 700;
        margin: 0 0 0.35rem 0;
    }
    .app-subtitle, .section-caption {
        color: var(--black) !important;
        opacity: 0.75;
        font-size: 0.95rem;
    }

    /* Cartes de saisie */
    [data-testid="stVerticalBlockBorderWrapper"] {
        background: var(--white);
        border: 1px solid var(--blue-200) !important;
        border-radius: 10px;
    }

    /* Boutons */
    .stButton > button {
        background: var(--blue-600);
        border: 1px solid var(--blue-600);
        border-radius: 8px;
        min-height: 2.8rem;
        font-weight: 600;
        box-shadow: none;
    }
    .stButton > button,
    .stButton > button p,
    .stButton > button span {
        color: var(--white) !important;
    }
    .stButton > button:hover {
        background: var(--blue-700);
        border-color: var(--blue-700);
    }
    .stButton > button:focus-visible {
        outline: 3px solid var(--blue-200);
        outline-offset: 1px;
    }

    /* Champs */
    div[data-baseweb="select"] > div {
        background: var(--white);
        border: 1px solid var(--blue-200);
        border-radius: 8px;
        color: var(--black);
    }
    div[data-baseweb="select"] * {
        color: var(--black) !important;
    }
    [data-testid="stFileUploader"] section {
        background: var(--blue-50);
        border: 1.5px dashed var(--blue-500);
        border-radius: 8px;
    }
    [data-testid="stFileUploader"] section:hover {
        background: var(--blue-100);
    }
    [data-testid="stFileUploader"] section * {
        color: var(--black) !important;
    }
    [data-testid="stFileUploader"] button {
        background: var(--white);
        border: 1px solid var(--blue-600);
    }
    [data-testid="stFileUploader"] button,
    [data-testid="stFileUploader"] button * {
        color: var(--blue-700) !important;
    }

    /* Résultat */
    .result-card {
        background: var(--white);
        border: 1px solid var(--blue-200);
        border-left: 6px solid var(--blue-600);
        border-radius: 10px;
        padding: 1.1rem 1.3rem;
    }
    .result-card.invalid {
        border-left-color: var(--black);
    }
    .result-label {
        color: var(--blue-700) !important;
        font-size: 0.85rem;
        font-weight: 600;
    }
    .result-title {
        color: var(--black) !important;
        font-size: 1.4rem;
        font-weight: 700;
        margin: 0.2rem 0;
    }
    .result-description {
        color: var(--black) !important;
        margin-bottom: 0;
    }

    /* Historique */
    .history-card {
        background: var(--white);
        border: 1px solid var(--blue-200);
        border-radius: 10px;
        padding: 0.85rem 1.1rem;
        margin-bottom: 0.6rem;
    }
    .history-meta {
        color: var(--black) !important;
        opacity: 0.7;
        font-size: 0.85rem;
        margin-top: 0.25rem;
    }
    .badge {
        display: inline-block;
        padding: 0.1rem 0.7rem;
        border-radius: 999px;
        font-size: 0.82rem;
        font-weight: 600;
    }
    .badge.ok {
        background: var(--blue-600);
        color: var(--white) !important;
    }
    .badge.ko {
        background: var(--white);
        color: var(--black) !important;
        border: 1.5px solid var(--black);
    }

    hr {
        border-color: var(--blue-200);
    }
    footer {
        visibility: hidden;
    }
</style>
""", unsafe_allow_html=True)


# ==========================================
# 3. INITIALISATION DE L'HISTORIQUE
# ==========================================

if "history" not in st.session_state:
    st.session_state.history = []


# ==========================================
# 4. EN-TÊTE
# ==========================================

st.markdown("""
<div class="app-header">
    <div class="app-eyebrow">Outil de contrôle documentaire</div>
    <h1 class="app-title">XML Validator</h1>
    <p class="app-subtitle">
        Vérifiez la conformité de vos documents XML à l'aide de différents schémas.
    </p>
</div>
""", unsafe_allow_html=True)

st.divider()


# ==========================================
# 5. IMPORTATION DES FICHIERS
# ==========================================

left_space, form_area, right_space = st.columns([1, 5, 1])

with form_area:
    st.subheader("1. Documents à vérifier")
    st.markdown(
        '<p class="section-caption">Ajoutez votre document XML puis choisissez le schéma correspondant.</p>',
        unsafe_allow_html=True
    )

    extensions = {
        "XSD": ["xsd"],
        "DTD": ["dtd"],
        "Schematron": ["sch"],
        "Relax NG": ["rng"]
    }

    method = st.selectbox(
        "Méthode de validation",
        ["XSD", "DTD", "Schematron", "Relax NG"]
    )

    col1, col2 = st.columns(2, gap="large")

    with col1:
        with st.container(border=True):
            st.markdown("**Document XML**")
            st.caption("Le fichier contenant les données à contrôler.")
            xml_file = st.file_uploader(
                "Importer un document XML",
                type=["xml"],
                key="xml"
            )

    with col2:
        with st.container(border=True):
            st.markdown("**Schéma de validation**")
            st.caption(f"Le schéma {method} utilisé pour contrôler le document.")
            schema_file = st.file_uploader(
                "Importer le schéma",
                type=extensions[method],
                key="schema"
            )

    button_left, button_center, button_right = st.columns([1, 2, 1])
    with button_center:
        validate_button = st.button(
            "Lancer la validation",
            use_container_width=True
        )


# ==========================================
# 7. FONCTION DE VALIDATION
# ==========================================

def validate_xml(xml_data, schema_data, method):

    parser = etree.XMLParser(
        no_network=True,
        resolve_entities=False
    )

    # Lecture du document XML
    document = etree.parse(
        BytesIO(xml_data),
        parser
    )

    # Validation DTD
    if method == "DTD":

        schema = etree.DTD(
            BytesIO(schema_data)
        )

        valid = schema.validate(document)
        errors = list(schema.error_log)

    # Validation XSD
    elif method == "XSD":

        schema_doc = etree.parse(
            BytesIO(schema_data),
            parser
        )

        schema = etree.XMLSchema(schema_doc)

        valid = schema.validate(document)
        errors = list(schema.error_log)

    # Validation Relax NG
    elif method == "Relax NG":

        schema_doc = etree.parse(
            BytesIO(schema_data),
            parser
        )

        schema = etree.RelaxNG(schema_doc)

        valid = schema.validate(document)
        errors = list(schema.error_log)

    # Validation Schematron
    elif method == "Schematron":

        schema_doc = etree.parse(
            BytesIO(schema_data),
            parser
        )

        schema = isoschematron.Schematron(
            schema_doc,
            store_report=True
        )

        valid = schema.validate(document)
        errors = list(schema.error_log)

    else:
        raise ValueError("Méthode de validation inconnue.")

    return valid, errors, schema


# ==========================================
# 8. AFFICHAGE DU RÉSULTAT
# ==========================================

if validate_button:

    if xml_file is None:
        st.warning("Veuillez importer un document XML.")

    elif schema_file is None:
        st.warning("Veuillez importer un schéma de validation.")

    else:

        with st.spinner("Analyse du document XML en cours..."):

            try:

                valid, errors, schema = validate_xml(
                    xml_file.getvalue(),
                    schema_file.getvalue(),
                    method
                )

                st.divider()
                st.subheader("2. Résultat de la validation")

                # Document valide
                if valid:

                    st.markdown("""
                    <div class="result-card">
                        <div class="result-label">Statut de validation</div>
                        <div class="result-title">Document valide</div>
                        <p class="result-description">
                            Le document XML respecte les règles du schéma sélectionné.
                        </p>
                    </div>
                    """, unsafe_allow_html=True)

                    status = "Valide"

                # Document invalide
                else:

                    st.markdown("""
                    <div class="result-card invalid">
                        <div class="result-label">Statut de validation</div>
                        <div class="result-title">Document non valide</div>
                        <p class="result-description">
                            Le document XML ne respecte pas toutes les règles du schéma.
                        </p>
                    </div>
                    """, unsafe_allow_html=True)

                    status = "Non valide"

                    if errors:
                        st.markdown("#### Détails des erreurs")

                        for error in errors:
                            st.error(
                                f"Ligne {error.line} : {error.message}"
                            )

                    if method == "Schematron":
                        if schema.validation_report is not None:

                            with st.expander("Consulter le rapport Schematron"):

                                st.code(
                                    etree.tostring(
                                        schema.validation_report,
                                        pretty_print=True,
                                        encoding="unicode"
                                    ),
                                    language="xml"
                                )

                # Enregistrement de l'historique
                st.session_state.history.insert(0, {
                    "fichier": xml_file.name,
                    "methode": method,
                    "resultat": status,
                    "date": datetime.now().strftime("%d/%m/%Y à %H:%M")
                })

                st.session_state.history = (
                    st.session_state.history[:10]
                )

            except etree.XMLSyntaxError as e:

                st.error("Le document XML contient une erreur de syntaxe.")
                st.code(str(e))

            except etree.XMLSchemaParseError as e:

                st.error("Le schéma XSD est incorrect.")
                st.code(str(e))

            except etree.DTDParseError as e:

                st.error("Le fichier DTD est incorrect.")
                st.code(str(e))

            except Exception as e:

                st.error("Une erreur est survenue pendant la validation.")
                st.code(str(e))


# ==========================================
# 9. HISTORIQUE DES VALIDATIONS
# ==========================================

st.divider()
st.subheader("3. Historique des validations")
st.markdown(
    '<p class="section-caption">Les dix dernières validations effectuées pendant cette session.</p>',
    unsafe_allow_html=True
)

if st.session_state.history:

    for item in st.session_state.history:

        badge = "ok" if item["resultat"] == "Valide" else "ko"

        st.markdown(f"""
        <div class="history-card">
            <div style="display:flex; justify-content:space-between; align-items:center; gap:1rem; flex-wrap:wrap;">
                <strong style="color:#000000;">{item['fichier']}</strong>
                <span class="badge {badge}">{item['resultat']}</span>
            </div>
            <div class="history-meta">
                Méthode : {item['methode']} &nbsp;|&nbsp; {item['date']}
            </div>
        </div>
        """, unsafe_allow_html=True)

    if st.button("Effacer l'historique"):
        st.session_state.history = []
        st.rerun()

else:
    st.info("Aucune validation effectuée pour le moment.")


# ==========================================
# 10. PIED DE PAGE
# ==========================================

st.divider()
st.markdown("""
<div style="text-align:center; padding:0.6rem 0; color:#000000; font-size:0.85rem;">
    <strong>XML Validator</strong><br>
    Application pédagogique de validation XML<br>
    Développée avec Python, Streamlit et lxml.
</div>
""", unsafe_allow_html=True)
