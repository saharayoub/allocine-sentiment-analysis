"""Interface web d'analyse de sentiment des critiques de films (phase 6 : déploiement).

Lancement, dans un terminal ouvert dans le dossier du projet :
    python -m streamlit run app.py

Design : style « AI-Native UI » (palette violet / cyan, Space Grotesk + DM Sans), icônes SVG (Lucide),
contraste ≥ 4,5:1, focus clavier visible, information jamais portée par la couleur seule,
animations désactivées si l'utilisateur préfère réduire les mouvements.
"""

import sys
from html import escape
from pathlib import Path

import altair as alt
import streamlit as st

sys.path.append(str(Path(__file__).resolve().parent / "src"))  # modules partagés : src/
from analyse_sentiment import analyser  # noqa: E402

st.set_page_config(page_title="CinéSentiment · Analyse de critiques", page_icon="🎬", layout="centered",
                   initial_sidebar_state="collapsed")


# ------------------------------------------------------------------ icônes SVG (Lucide, licence ISC)
def icone(contenu, taille=20, classe=""):
    return (f'<svg class="ico {classe}" width="{taille}" height="{taille}" viewBox="0 0 24 24" fill="none" '
            f'stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" '
            f'aria-hidden="true">{contenu}</svg>')


SVG = {
    "film": '<rect width="18" height="18" x="3" y="3" rx="2"/><path d="M7 3v18"/><path d="M3 7.5h4"/><path d="M3 12h18"/>'
            '<path d="M3 16.5h4"/><path d="M17 3v18"/><path d="M17 7.5h4"/><path d="M17 16.5h4"/>',
    "smile": '<circle cx="12" cy="12" r="10"/><path d="M8 14s1.5 2 4 2 4-2 4-2"/><line x1="9" x2="9.01" y1="9" y2="9"/>'
             '<line x1="15" x2="15.01" y1="9" y2="9"/>',
    "frown": '<circle cx="12" cy="12" r="10"/><path d="M16 16s-1.5-2-4-2-4 2-4 2"/><line x1="9" x2="9.01" y1="9" y2="9"/>'
             '<line x1="15" x2="15.01" y1="9" y2="9"/>',
    "meh": '<circle cx="12" cy="12" r="10"/><line x1="8" x2="16" y1="15" y2="15"/><line x1="9" x2="9.01" y1="9" y2="9"/>'
           '<line x1="15" x2="15.01" y1="9" y2="9"/>',
    "alert": '<path d="m21.73 18-8-14a2 2 0 0 0-3.48 0l-8 14A2 2 0 0 0 4 21h16a2 2 0 0 0 1.73-3"/><path d="M12 9v4"/>'
             '<path d="M12 17h.01"/>',
    "target": '<circle cx="12" cy="12" r="10"/><circle cx="12" cy="12" r="6"/><circle cx="12" cy="12" r="2"/>',
    "database": '<ellipse cx="12" cy="5" rx="9" ry="3"/><path d="M3 5V19A9 3 0 0 0 21 19V5"/><path d="M3 12A9 3 0 0 0 21 12"/>',
    "layers": '<path d="m12.83 2.18a2 2 0 0 0-1.66 0L2.6 6.08a1 1 0 0 0 0 1.83l8.58 3.91a2 2 0 0 0 1.66 0l8.58-3.9a1 1 0 0 0 0-1.83Z"/>'
              '<path d="m22 17.65-9.17 4.16a2 2 0 0 1-1.66 0L2 17.65"/><path d="m22 12.65-9.17 4.16a2 2 0 0 1-1.66 0L2 12.65"/>',
    "up": '<polyline points="22 7 13.5 15.5 8.5 10.5 2 17"/><polyline points="16 7 22 7 22 13"/>',
    "down": '<polyline points="22 17 13.5 8.5 8.5 13.5 2 7"/><polyline points="16 17 22 17 22 11"/>',
    "sparkles": '<path d="M9.937 15.5A2 2 0 0 0 8.5 14.063l-6.135-1.582a.5.5 0 0 1 0-.962L8.5 9.936A2 2 0 0 0 9.937 8.5'
                'l1.582-6.135a.5.5 0 0 1 .963 0L14.063 8.5A2 2 0 0 0 15.5 9.937l6.135 1.581a.5.5 0 0 1 0 .964L15.5 14.063'
                'a2 2 0 0 0-1.437 1.437l-1.582 6.135a.5.5 0 0 1-.963 0z"/>',
    "book": '<path d="M2 3h6a4 4 0 0 1 4 4v14a3 3 0 0 0-3-3H2z"/><path d="M22 3h-6a4 4 0 0 0-4 4v14a3 3 0 0 1 3-3h7z"/>',
    "clapper": '<path d="M20.2 6 3 11l-.9-2.4c-.3-1.1.3-2.2 1.3-2.5l13.5-4c1.1-.3 2.2.3 2.5 1.3Z"/><path d="m6.2 5.3 3.1 3.9"/>'
               '<path d="m12.4 3.4 3.1 4"/><path d="M3 11h18v8a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2Z"/>',
    "trash": '<path d="M3 6h18"/><path d="M19 6v14c0 1-1 2-2 2H7c-1 0-2-1-2-2V6"/><path d="M8 6V4c0-1 1-2 2-2h4c1 0 2 1 2 2v2"/>'
             '<line x1="10" x2="10" y1="11" y2="17"/><line x1="14" x2="14" y1="11" y2="17"/>',
    "hourglass": '<path d="M5 22h14"/><path d="M5 2h14"/><path d="M17 22v-4.172a2 2 0 0 0-.586-1.414L12 12l-4.414 4.414'
                 'A2 2 0 0 0 7 17.828V22"/><path d="M7 2v4.172a2 2 0 0 0 .586 1.414L12 12l4.414-4.414A2 2 0 0 0 17 6.172V2"/>',
    "help": '<circle cx="12" cy="12" r="10"/><path d="M9.09 9a3 3 0 0 1 5.83 1c0 2-3 3-3 3"/><path d="M12 17h.01"/>',
}

THEMES = {
    "Jeu d'acteurs et effets spéciaux": ("sparkles", "Le spectateur reproche le jeu des acteurs ou des effets spéciaux ratés."),
    "Histoire sans intérêt, déception": ("book", "L'histoire n'a pas convaincu : manque d'intérêt, déception par rapport aux attentes."),
    "Réalisation et personnages": ("clapper", "La mise en scène ou des personnages sans profondeur sont en cause."),
    "Rejet total (nul, navet)": ("trash", "Rejet global du film, sans nuance : « nul », « navet », « à éviter »."),
    "Ennui et longueurs": ("hourglass", "Le film est jugé long, lent, ennuyeux."),
    "Comédies pas drôles": ("meh", "Une comédie qui ne fait pas rire : gags ratés, humour qui tombe à plat."),
}

EXEMPLES = {
    "Pas mal": "Pas mal du tout, je recommande !",
    "Pas terrible": "Franchement pas terrible, je me suis ennuyé.",
    "Acteurs ratés": "Les acteurs jouent très mal et les effets spéciaux sont ridicules.",
    "Chef-d'œuvre": "Un chef-d'œuvre absolu, les acteurs sont bouleversants.",
    "Ironie": "Quel film incroyable... pour s'endormir.",
}

# ------------------------------------------------------------------ style (design tokens)
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;700&family=Space+Grotesk:wght@500;600;700&display=swap');

:root {
  --primary: #7C3AED; --primary-dark: #6D28D9; --secondary: #A78BFA; --accent: #0891B2;
  --bg: #FAF5FF; --fg: #1E1B4B; --card: #FFFFFF; --muted: #ECEEF9; --muted-fg: #475569; --border: #DDD6FE;
  --pos: #047857; --pos-bg: #ECFDF5; --pos-border: #A7F3D0;
  --neg: #B91C1C; --neg-bg: #FEF2F2; --neg-border: #FECACA;
  --warn: #92400E; --warn-bg: #FFFBEB; --warn-border: #FDE68A;
  --ring: #7C3AED; --radius: 18px; --font-head: 'Space Grotesk', 'Segoe UI', sans-serif;
  --font-body: 'DM Sans', 'Segoe UI', system-ui, sans-serif;
}
html, body, .stApp, .stMarkdown, .stTextArea textarea, .stButton button, p, li, label { font-family: var(--font-body); }
.stApp { background:
  radial-gradient(1200px 500px at 0% -10%, #EDE9FE 0%, transparent 60%),
  radial-gradient(900px 400px at 110% 0%, #CFFAFE 0%, transparent 55%), var(--bg); color: var(--fg); }
#MainMenu, footer, header[data-testid="stHeader"], [data-testid="stToolbar"], [data-testid="stDecoration"],
[data-testid="stSidebarCollapsedControl"] { display: none !important; }
.block-container { padding-top: 1.4rem; padding-bottom: 3rem; max-width: 880px; }
.ico { flex-shrink: 0; vertical-align: middle; }

/* ---------- barre du haut ---------- */
.topbar { display: flex; align-items: center; justify-content: space-between; margin-bottom: 1.6rem; gap: 1rem; flex-wrap: wrap; }
.brand { display: flex; align-items: center; gap: .6rem; font-family: var(--font-head); font-weight: 700; font-size: 1.15rem; color: var(--fg); }
.brand .logo { width: 38px; height: 38px; border-radius: 12px; display: grid; place-items: center; color: white;
  background: linear-gradient(135deg, var(--primary), var(--accent)); box-shadow: 0 8px 20px -10px rgba(124,58,237,.8); }
.model-pill { display: inline-flex; align-items: center; gap: .45rem; font-size: .82rem; color: var(--muted-fg);
  background: var(--card); border: 1px solid var(--border); padding: .35rem .8rem; border-radius: 999px; }
.dot { width: 8px; height: 8px; border-radius: 50%; background: #10B981; box-shadow: 0 0 0 3px #D1FAE5; }

/* ---------- en-tête ---------- */
.hero h1 { font-family: var(--font-head); font-size: 2.6rem; line-height: 1.08; font-weight: 700; color: var(--fg);
  letter-spacing: -.02em; margin: 0 0 .7rem; padding: 0; }
.hero h1 .grad { background: linear-gradient(90deg, var(--primary), var(--accent)); -webkit-background-clip: text;
  background-clip: text; color: transparent; }
.hero p { font-size: 1.08rem; color: var(--muted-fg); margin: 0 0 1.3rem; max-width: 640px; line-height: 1.55; }
.stats { display: grid; grid-template-columns: repeat(3, 1fr); gap: .8rem; margin-bottom: 1.8rem; }
.stat { display: flex; gap: .75rem; align-items: center; background: var(--card); border: 1px solid var(--border);
  border-radius: 16px; padding: .85rem 1rem; }
.stat .si { width: 40px; height: 40px; border-radius: 12px; display: grid; place-items: center; background: #F3E8FF; color: var(--primary); }
.stat b { display: block; font-family: var(--font-head); font-size: 1.25rem; color: var(--fg); line-height: 1.1; }
.stat span { font-size: .8rem; color: var(--muted-fg); }

/* ---------- carte de saisie ---------- */
.section-title { font-family: var(--font-head); font-size: .95rem; font-weight: 600; color: var(--fg); margin: .2rem 0 .55rem; }
.hint { font-size: .85rem; color: var(--muted-fg); margin: -.3rem 0 .6rem; }
.stTextArea label p { font-family: var(--font-head) !important; font-weight: 600 !important; color: var(--fg) !important; font-size: .95rem !important; }
.stTextArea textarea { border-radius: var(--radius) !important; border: 1.5px solid var(--border) !important;
  background: var(--card) !important; color: var(--fg) !important; font-size: 1rem !important; padding: 1rem 1.1rem !important;
  line-height: 1.55 !important; transition: border-color .2s ease, box-shadow .2s ease; }
.stTextArea textarea:focus { border-color: var(--primary) !important; box-shadow: 0 0 0 4px rgba(124,58,237,.18) !important; }
.stButton button { cursor: pointer; border-radius: 999px !important; border: 1px solid var(--border) !important;
  background: var(--card) !important; color: var(--fg) !important; font-weight: 500 !important; font-size: .88rem !important;
  min-height: 44px; transition: border-color .18s ease, color .18s ease, background .18s ease, transform .18s ease; }
.stButton button:hover { border-color: var(--secondary) !important; color: var(--primary) !important; background: #FBF8FF !important; }
.stButton button:focus-visible { outline: 3px solid var(--ring) !important; outline-offset: 2px !important; }
.stButton button[kind="primary"], .stButton button[data-testid="stBaseButton-primary"] {
  background: linear-gradient(135deg, var(--primary), var(--primary-dark)) !important; color: #FFFFFF !important;
  border: none !important; font-family: var(--font-head) !important; font-size: 1.02rem !important; font-weight: 600 !important;
  min-height: 52px; box-shadow: 0 14px 28px -14px rgba(124,58,237,.85); }
.stButton button[kind="primary"]:hover { filter: brightness(1.08); color: #FFFFFF !important; }

/* ---------- résultat ---------- */
.reveal { animation: fadeUp .28s ease-out both; }
@keyframes fadeUp { from { opacity: 0; transform: translateY(8px); } to { opacity: 1; transform: none; } }
@media (prefers-reduced-motion: reduce) { .reveal { animation: none; } .stButton button { transition: none; } }

.result { display: flex; align-items: center; gap: 1.3rem; border-radius: 22px; padding: 1.4rem 1.5rem; border: 1.5px solid;
  background: var(--card); margin: 1.4rem 0 1rem; box-shadow: 0 18px 40px -28px rgba(30,27,75,.45); }
.result.pos { border-color: var(--pos-border); } .result.neg { border-color: var(--neg-border); }
.result .face { width: 64px; height: 64px; border-radius: 18px; display: grid; place-items: center; flex-shrink: 0; }
.result.pos .face { background: var(--pos-bg); color: var(--pos); } .result.neg .face { background: var(--neg-bg); color: var(--neg); }
.result .tag { display: inline-block; font-size: .75rem; font-weight: 700; letter-spacing: .06em; text-transform: uppercase;
  padding: .2rem .6rem; border-radius: 999px; margin-bottom: .35rem; }
.result.pos .tag { background: var(--pos-bg); color: var(--pos); } .result.neg .tag { background: var(--neg-bg); color: var(--neg); }
.result .verdict { font-family: var(--font-head); font-size: 1.6rem; font-weight: 700; color: var(--fg); line-height: 1.15; }
.result .sub { color: var(--muted-fg); font-size: .92rem; margin-top: .25rem; }
.gauge { --p: 50; --c: var(--pos); width: 104px; height: 104px; border-radius: 50%; flex-shrink: 0; margin-left: auto;
  background: conic-gradient(var(--c) calc(var(--p) * 1%), var(--muted) 0); display: grid; place-items: center; }
.gauge div { width: 80px; height: 80px; border-radius: 50%; background: var(--card); display: grid; place-items: center;
  text-align: center; font-family: var(--font-head); font-weight: 700; font-size: 1.3rem; color: var(--fg); line-height: 1.05; }
.gauge small { display: block; font-family: var(--font-body); font-size: .68rem; font-weight: 500; color: var(--muted-fg); }

.callout { display: flex; gap: .7rem; align-items: flex-start; border-radius: 14px; padding: .8rem 1rem; font-size: .92rem;
  background: var(--warn-bg); border: 1px solid var(--warn-border); color: var(--warn); margin-bottom: 1rem; }

.card { background: var(--card); border: 1px solid var(--border); border-radius: var(--radius); padding: 1.2rem 1.3rem; margin-bottom: 1rem; }
.card-title { display: flex; align-items: center; gap: .5rem; font-family: var(--font-head); font-weight: 600; font-size: .95rem;
  color: var(--fg); margin-bottom: .9rem; }
.theme { display: flex; gap: 1rem; align-items: center; }
.theme .ti { width: 56px; height: 56px; border-radius: 16px; display: grid; place-items: center; background: var(--neg-bg); color: var(--neg); flex-shrink: 0; }
.theme b { font-family: var(--font-head); font-size: 1.15rem; color: var(--fg); }
.theme p { color: var(--muted-fg); font-size: .92rem; margin: .2rem 0 0; }

.chips { display: flex; flex-wrap: wrap; gap: .5rem; }
.chip { display: inline-flex; align-items: center; gap: .35rem; border-radius: 999px; padding: .4rem .8rem; font-size: .9rem;
  font-weight: 600; border: 1px solid; white-space: nowrap; }
.chip.p { background: var(--pos-bg); color: var(--pos); border-color: var(--pos-border); }
.chip.n { background: var(--neg-bg); color: var(--neg); border-color: var(--neg-border); }
.chip i { font-style: normal; font-weight: 500; font-size: .8rem; opacity: .85; }
.legend { display: flex; gap: 1.2rem; flex-wrap: wrap; color: var(--muted-fg); font-size: .82rem; margin-top: .9rem; }
.legend span { display: inline-flex; align-items: center; gap: .3rem; }

.steps { display: flex; flex-wrap: wrap; gap: .4rem; align-items: center; font-size: .82rem; color: var(--muted-fg); }
.steps b { background: var(--muted); color: var(--fg); font-weight: 600; padding: .25rem .6rem; border-radius: 8px; }
.foot { text-align: center; color: var(--muted-fg); font-size: .8rem; margin-top: 2.2rem; }

@media (max-width: 640px) {
  .hero h1 { font-size: 2rem; } .stats { grid-template-columns: 1fr; }
  .result { flex-wrap: wrap; } .gauge { margin-left: 0; }
}
</style>
""", unsafe_allow_html=True)

# ------------------------------------------------------------------ barre du haut et en-tête
st.markdown(f"""
<div class="topbar">
  <div class="brand"><div class="logo">{icone(SVG["film"], 20)}</div>CinéSentiment</div>
  <div class="model-pill"><span class="dot"></span>Modèle actif · TF-IDF + Régression Logistique</div>
</div>
<div class="hero">
  <h1>Que pense vraiment le public <span class="grad">de ce film&nbsp;?</span></h1>
  <p>Collez une critique : le modèle prédit son sentiment, explique sa décision mot par mot
     et, si elle est négative, identifie de quoi le spectateur se plaint.</p>
</div>
<div class="stats">
  <div class="stat"><div class="si">{icone(SVG["target"])}</div><div><b>94,1 %</b><span>d'accuracy sur le jeu de test</span></div></div>
  <div class="stat"><div class="si">{icone(SVG["database"])}</div><div><b>200 000</b><span>critiques Allociné analysées</span></div></div>
  <div class="stat"><div class="si">{icone(SVG["layers"])}</div><div><b>6 thèmes</b><span>de plainte (K-Means)</span></div></div>
</div>
""", unsafe_allow_html=True)

# ------------------------------------------------------------------ saisie
if "critique" not in st.session_state:
    # une critique peut être passée dans l'adresse de la page : http://localhost:8501/?q=Pas+mal+du+tout
    st.session_state.critique = st.query_params.get("q", "")

st.markdown('<div class="section-title">Essayer un exemple</div>', unsafe_allow_html=True)
colonnes = st.columns(len(EXEMPLES))
for col, (nom, texte) in zip(colonnes, EXEMPLES.items()):
    if col.button(nom, use_container_width=True, help=texte):
        st.session_state.critique = texte

critique = st.text_area("Votre critique", key="critique", height=130,
                        placeholder="Exemple : un scénario original et des acteurs excellents, je recommande !")
analyser_clic = st.button("Analyser la critique", type="primary", use_container_width=True)

# ------------------------------------------------------------------ résultat
if analyser_clic or critique.strip():
    if not critique.strip():
        st.warning("Écrivez d'abord une critique.")
        st.stop()

    with st.spinner("Analyse en cours…"):
        r = analyser(critique)
    if r["texte_nettoye"] == "":
        st.warning("Après nettoyage, cette critique ne contient aucun mot exploitable (seulement des chiffres, "
                   "de la ponctuation ou des mots vides). Ajoutez quelques mots.")
        st.stop()

    proba = r["proba_positif"]
    positif = r["sentiment"] == "Positif"
    confiance = proba if positif else 1 - proba
    classe = "pos" if positif else "neg"
    couleur = "var(--pos)" if positif else "var(--neg)"
    verdict = "Critique positive" if positif else "Critique négative"
    tag = "Positif" if positif else "Négatif"

    st.markdown(f"""
    <div class="result {classe} reveal" role="status">
      <div class="face">{icone(SVG["smile" if positif else "frown"], 34)}</div>
      <div>
        <span class="tag">{tag}</span>
        <div class="verdict">{verdict}</div>
        <div class="sub">Confiance du modèle : <b>{confiance:.0%}</b> · probabilité d'être positive : <b>{proba:.3f}</b></div>
      </div>
      <div class="gauge" style="--p:{confiance * 100:.1f}; --c:{couleur}" aria-label="Confiance {confiance:.0%}">
        <div>{confiance:.0%}<small>confiance</small></div>
      </div>
    </div>
    """, unsafe_allow_html=True)

    if 0.35 <= proba <= 0.65:
        st.markdown(f'<div class="callout reveal">{icone(SVG["alert"])}<div><b>Le modèle hésite</b> : la probabilité '
                    f'est proche de 0,5. La critique est peut-être mitigée, ironique ou ambiguë.</div></div>',
                    unsafe_allow_html=True)

    if not positif:
        theme = r["theme"]
        nom_icone, description = THEMES.get(theme, ("help", "La critique ne contient aucun mot-clé de plainte connu."))
        st.markdown(f"""
        <div class="card reveal">
          <div class="card-title">De quoi se plaint le spectateur ?</div>
          <div class="theme">
            <div class="ti">{icone(SVG[nom_icone], 28)}</div>
            <div><b>{escape(theme)}</b><p>{description}</p></div>
          </div>
        </div>
        """, unsafe_allow_html=True)

    contrib = r["contributions"]
    if not contrib.empty:
        chips = "".join(
            f'<span class="chip {"p" if v > 0 else "n"}">{icone(SVG["up" if v > 0 else "down"], 15)}'
            f'{escape(t)}<i>{v:+.2f}</i></span>'
            for t, v in contrib.items())
        st.markdown(f"""
        <div class="card reveal">
          <div class="card-title">Les mots qui ont pesé dans la décision</div>
          <div class="chips">{chips}</div>
          <div class="legend">
            <span style="color:var(--pos)">{icone(SVG["up"], 15)} pousse vers « positif »</span>
            <span style="color:var(--neg)">{icone(SVG["down"], 15)} pousse vers « négatif »</span>
            <span>Contribution = poids TF-IDF × coefficient du modèle · termes racinisés</span>
          </div>
        </div>
        """, unsafe_allow_html=True)

        with st.expander("Voir le détail : graphique des contributions et pipeline"):
            tableau = contrib.rename_axis("Terme").reset_index(name="Contribution")
            tableau["Effet"] = ["vers positif" if v > 0 else "vers négatif" for v in tableau["Contribution"]]
            graphique = alt.Chart(tableau).mark_bar(cornerRadius=6).encode(
                x=alt.X("Contribution:Q", title="Contribution"),
                y=alt.Y("Terme:N", sort="-x", title=None),
                color=alt.Color("Effet:N", title=None,
                                scale=alt.Scale(domain=["vers positif", "vers négatif"], range=["#047857", "#B91C1C"]),
                                legend=alt.Legend(orient="bottom")),
                tooltip=["Terme", alt.Tooltip("Contribution:Q", format="+.3f"), "Effet"],
            ).properties(height=alt.Step(28))
            st.altair_chart(graphique, use_container_width=True)
            st.markdown('<div class="steps"><b>Texte brut</b>→<b>Nettoyage + racinisation</b>→<b>TF-IDF (50 000 termes)</b>'
                        '→<b>Régression Logistique</b>→<b>K-Means (si négatif)</b></div>', unsafe_allow_html=True)
            st.caption("Texte après nettoyage (entrée du modèle) :")
            st.code(r["texte_nettoye"], language=None)

st.markdown('<div class="foot">Projet « Fouille de données massives » · Text Mining · méthodologie CRISP-DM</div>',
            unsafe_allow_html=True)
