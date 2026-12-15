import tempfile
from pathlib import Path
import streamlit as st
import pathlib
_st_index = pathlib.Path(st.__file__).parent / 'static' / 'index.html'
_meta_tag = '<meta name="google-site-verification" content="LKyY3f7Z56ITceC5PWRd3g73-mGfnEe8gPKGZrztQTU" />'
if _st_index.exists():
    _html = _st_index.read_text(encoding='utf-8')
    if _meta_tag not in _html:
        _st_index.write_text(_html.replace('<head>', '<head>' + _meta_tag, 1), encoding='utf-8')
from mailhygiene.processor import clean_csv_file, validate_single_email

st.set_page_config(page_title="MailHygiene - Email List Cleaner", page_icon="✉️", layout="centered")

st.title("✉️ MailHygiene")
st.caption("Nettoyeur et validateur de listes d'emails rapide et 100 % local (Syntaxe, fautes de frappe, domaines jetables et DNS/MX).")

tab_csv, tab_single = st.tabs(["📂 Nettoyer un fichier CSV", "🔍 Tester une adresse unique"])

with tab_csv:
    uploaded_file = st.file_uploader("Glissez votre fichier CSV ici", type=["csv"])
    col1, col2 = st.columns(2)
    with col1:
        fix_typos = st.checkbox("Corriger les fautes de frappe (@gmial.com)", value=True)
        deduplicate = st.checkbox("Supprimer les doublons", value=True)
    with col2:
        check_mx = st.checkbox("Vérifier les serveurs mail (DNS / MX)", value=True)
        custom_col = st.text_input("Nom de la colonne email (optionnel)", placeholder="Auto-détection")

    if uploaded_file is not None and st.button("Lancer le nettoyage", type="primary"):
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp_dir_path = Path(tmpdir)
            in_path = tmp_dir_path / "input.csv"
            clean_path = tmp_dir_path / "clean_emails.csv"
            rej_path = tmp_dir_path / "rejected_emails.csv"

            in_path.write_bytes(uploaded_file.getvalue())

            try:
                with st.spinner("Analyse des adresses et vérification DNS en cours..."):
                    stats = clean_csv_file(
                        input_path=in_path,
                        clean_output_path=clean_path,
                        rejected_output_path=rej_path,
                        email_column=custom_col.strip() or None,
                        auto_fix_typos=fix_typos,
                        check_mx=check_mx,
                        deduplicate=deduplicate,
                    )

                st.success("Nettoyage terminé !")
                m1, m2, m3, m4 = st.columns(4)
                m1.metric("Total", stats["total"])
                m2.metric("Valides", stats["valid"])
                m3.metric("Rejetés", stats["rejected"])
                m4.metric("Doublons", stats["duplicates_removed"])

                d1, d2 = st.columns(2)
                with d1:
                    st.download_button(
                        label="⬇️ Télécharger clean_emails.csv",
                        data=clean_path.read_bytes(),
                        file_name="clean_emails.csv",
                        mime="text/csv",
                    )
                with d2:
                    st.download_button(
                        label="⬇️ Télécharger rejected_emails.csv",
                        data=rej_path.read_bytes(),
                        file_name="rejected_emails.csv",
                        mime="text/csv",
                    )
            except Exception as e:
                st.error(f"Erreur lors du traitement : {e}")

with tab_single:
    single_email = st.text_input("Entrez une adresse email à tester", placeholder="ex: jean.dupont@gmial.com")
    if single_email:
        res = validate_single_email(single_email)
        if res.valid:
            msg = f"Adresse valide : **{res.cleaned}**"
            if res.typo_fixed:
                msg += " (faute de frappe corrigée automatiquement)"
            st.success(msg)
        else:
            st.error(f"Adresse invalide (`{res.reason}`) : **{res.cleaned}**")