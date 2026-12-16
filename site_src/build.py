"""Génère site/index.html à partir du gabarit et des données ci-dessous.
Modifie les listes (veille, itinéraire…), puis relance : python3 build.py
"""
import json, os, re, html

HERE = os.path.dirname(os.path.abspath(__file__))
ICONS_DIR = os.path.join(HERE, "..", "node_modules", "simple-icons", "icons")
OUT = os.path.join(HERE, "..", "public", "index.html")

def icon(slug, label, color=None):
    """Pastille d'appli : logo Simple Icons si dispo, sinon monogramme."""
    path = os.path.join(ICONS_DIR, f"{slug}.svg")
    if slug and os.path.exists(path):
        svg = open(path).read()
        d = re.search(r'<path d="([^"]+)"', svg).group(1)
        col = color or "#16141c"
        inner = f'<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="{col}" d="{d}"/></svg>'
    else:
        initials = "".join(w[0] for w in label.split()[:2]).upper()
        inner = f'<span class="mono-ic" style="background:{color or "#16141c"}" aria-hidden="true">{initials}</span>'
    return f'<span class="app">{inner}{html.escape(label)}</span>'

# ---------- Comparateur ----------
Y, N, P = '<span class="yes">Oui</span>', '<span class="no">Non</span>', '<span class="part">Partiel</span>'
rows = [
    ("Code avec un agent IA (Claude Code)", N, Y, Y),
    ("Projet IA déployé en ligne", N, P, '<span class="yes">Findi</span>'),
    ("Agent construit pour vos données eSIM", N, N, '<span class="yes">agent-e-sim</span>'),
    ("Supabase · Vercel · GitHub", P, Y, Y),
    ("SEO technique + GEO (AI Overviews, ChatGPT)", N, N, Y),
    ("Ads Meta & Google, e-commerce", N, N, Y),
    ("Tournage + montage vidéo", N, N, '<span class="yes">Reconnue pour ça</span>'),
    ("A déjà voyagé avec une eSIM", N, N, Y),
    ("Anglais", P, P, '<span class="yes">C1 · TOEIC</span>'),
]
cells = []
for i, (label, a, b, c) in enumerate(rows):
    cells += [f'<div class="rl" role="cell">{label}</div>', f'<div class="c1" role="cell">{a}</div>',
              f'<div class="c2" role="cell">{b}</div>', f'<div class="me" role="cell">{c}</div>']
cells += ['<div class="rl last" role="cell"><b>Gratification</b></div>',
          '<div class="c1 last price" role="cell">4,50 €/h</div>',
          '<div class="c2 last price" role="cell">4,50 €/h</div>',
          '<div class="me last price" role="cell">4,50 €/h</div>']
ROWS = "\n".join(cells)

# ---------- Couverture (bars = niveau sur 4, à ajuster honnêtement) ----------
zones = [
    ("Agents IA", 4, "Je code tous les jours avec un agent : je pose le plan, je pilote, je vérifie.",
     [("claude", "Claude Code", "#D97757"), ("anthropic", "API Claude", None), ("cursor", "Cursor", None), ("", "Lovable", "#ff4f7b"), ("perplexity", "Perplexity", "#1FB8CD")]),
    ("Web & produit", 4, "Du front au back, et jusqu'à la mise en ligne.",
     [("nextdotjs", "Next.js", None), ("supabase", "Supabase", "#3FCF8E"), ("vercel", "Vercel", None), ("github", "GitHub", None), ("typescript", "TypeScript", "#3178C6"), ("vuedotjs", "Vue.js", "#4FC08D"), ("laravel", "Laravel", "#FF2D20"), ("python", "Python", "#3776AB")]),
    ("Data", 3, "Vérifier qu'un chiffre est juste et savoir d'où il vient.",
     [("python", "Python", "#3776AB"), ("", "SQL", "#6c6577"), ("supabase", "Postgres", "#3FCF8E"), ("googleanalytics", "Analytics", "#E37400")]),
    ("SEO & GEO", 4, "Pages locales, données structurées, et visibilité dans les IA génératives.",
     [("googlesearchconsole", "Search Console", "#458CF5"), ("googleanalytics", "GA4", "#E37400"), ("", "Schema.org", "#6c6577"), ("perplexity", "Suivi GEO", "#1FB8CD")]),
    ("Contenu & vidéo", 4, "Tournage, montage, sous-titres, formats courts.",
     [("", "CapCut Pro", "#000000"), ("", "Canva", "#00C4CC"), ("tiktok", "TikTok", None), ("instagram", "Instagram", "#E4405F")]),
    ("Ads & e-commerce", 3, "Acquisition payante et tunnel de vente.",
     [("meta", "Meta Ads", "#0467DF"), ("googleads", "Google Ads", "#4285F4"), ("shopify", "Shopify", "#7AB55C")]),
    ("Bonus de l'offre", 2, "Ce que j'apprendrai vite pendant le stage.",
     [("n8n", "n8n", "#EA4B71"), ("wordpress", "WordPress", "#21759B")]),
]
z = []
for name, lvl, desc, apps in zones:
    bars = "".join(f'<i{"" if k < lvl else " class=\"off\""}></i>' for k in range(4))
    z.append(f'''<article class="zone"><div class="zone-top"><h3>{name}</h3>
<span class="bars" role="img" aria-label="Réseau : {lvl} barres sur 4">{bars}</span></div>
<p>{desc}</p><div class="apps">{"".join(icon(*a) for a in apps)}</div></article>''')
ZONES = "\n".join(z)

# ---------- Veille (À PERSONNALISER avec tes vraies sources) ----------
ticker = ["Claude Code & sous-agents", "MCP", "Google AI Overviews", "GEO : être cité par ChatGPT",
          "llms.txt", "iSIM & eSIM intégrées", "n8n + agents", "Core Web Vitals", "A/B tests côté serveur"]
TICKER = "".join(f"<span>{t}</span>" for t in ticker * 2)
watch = [
    ("Agents", "Coder en pilotant des agents", "Plan, sous-agents, tests : le dev passe de « j'écris » à « je pilote et je vérifie »."),
    ("GEO", "Être la source citée par les IA", "Données structurées, pages qui répondent net, fraîcheur des prix : ce qui fait qu'une IA vous cite."),
    ("Télécoms", "eSIM, iSIM et voyage", "Plus de téléphones en eSIM seule, et des offres qui changent vite. La donnée fiable devient l'avantage concurrentiel."),
    ("Data", "Fiabiliser avant d'afficher", "Contrôles automatiques, alertes sur les écarts de prix, traçabilité de chaque chiffre affiché."),
]
WATCH = "\n".join(f'<article><span class="mono" style="color:var(--mauve-d)">{a}</span><h3>{b}</h3><p>{c}</p></article>' for a, b, c in watch)

# ---------- Itinéraire ----------
route = [
    ("2020 → 2023", "Lycée Van Gogh, Ermont", "Bac Maths-Physique, mention assez bien.", False),
    ("Depuis 2023", "Professeure particulière", "Anglais, maths et physique, de la primaire au lycée. J'y ai appris à expliquer clairement.", False),
    ("Depuis 2024", "BUT Informatique · Sorbonne Paris Nord", "3e année. Projets : suivi logistique en Laravel avec un bot IA, plateforme de diagnostic mécanique pilotée par des LLM.", False),
    ("Depuis 2025", "Étudiante Relais Santé", "Écoute, orientation, et création de campagnes de sensibilisation.", False),
    ("Janv. → mars 2026", "Stage développement web · laboratoire (CNRS)", "Bibliothèque de composants Vue.js/Vuetify, plateforme de tests et de doc, TypeScript et conventions Git.", False),
    ("2026", "Findi, en parallèle", "Mon projet perso, conçu, codé et mis en ligne avec Claude Code.", False),
    ("Avril 2027", "MyBestSim · destination", "Stage Développeur Agents IA & Data, 6 mois, 100 % remote.", True),
]
ROUTE = "\n".join(f'<div class="stop{" dest" if d else ""}"><span class="dot" aria-hidden="true"></span><span class="when mono">{w}</span><div><h3>{t}</h3><p>{p}</p></div></div>' for w, t, p, d in route)

# ---------- QR (généré dans le navigateur, vers le CV de l'URL réelle du site) ----------
QR = '''<div id="qr" aria-label="QR code vers le CV en PDF" role="img"></div>
<script src="vendor/qrcode.js"></script>
<script>(function(){try{var u=new URL('cv/Weame_EL_MOUTTAQUI_CV.pdf',location.href).href;var q=qrcode(0,'M');q.addData(u);q.make();
document.getElementById('qr').innerHTML=q.createSvgTag({cellSize:4,margin:0,scalable:true});}catch(e){}})();</script>'''

s = open(os.path.join(HERE, "index.template.html")).read()
for k, v in dict(ROWS=ROWS, ZONES=ZONES, TICKER=TICKER, WATCH=WATCH, ROUTE=ROUTE, QR=QR).items():
    s = s.replace("{{" + k + "}}", v)
os.makedirs(os.path.dirname(OUT), exist_ok=True)
open(OUT, "w").write(s)
print("OK ->", os.path.abspath(OUT), len(s) // 1024, "Ko")
