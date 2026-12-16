# Candidature MyBestSim · Weame EL MOUTTAQUI

🔗 **Site en ligne : https://my-best-sim-hjoq.vercel.app**

Site conçu spécialement pour ma candidature au stage **Développeur Agents IA & Data** chez MyBestSim (avril 2027, 6 mois). Comme MyBestSim compare des eSIM, j'ai présenté ma candidature sous la forme d'un comparateur :

- une **carte eSIM en 3D** qu'on fait tourner à la souris (three.js) ;
- un **tableau comparatif** de trois « forfaits » de stagiaires ;
- mes **compétences**, présentées comme une couverture réseau, avec les outils que j'utilise ;
- mes **preuves** : [Findi](https://github.com/WeameELM/findi) et [agent-e-sim](https://github.com/WeameELM/agent-e-sim), l'agent construit pour cette candidature ;
- ma **veille tech**, mon **parcours** présenté comme un itinéraire, et un **QR code** qui mène au CV en PDF.

## Choix techniques

- **Site statique**, un seul fichier HTML, sans framework : il s'affiche vite et ne dépend d'aucun service externe (three.js, les polices et le QR code sont hébergés avec le site).
- **SEO** : balises meta, Open Graph, URL canonique et données structurées `Person` (Schema.org).
- **Accessibilité** : lien d'évitement, focus visible, libellés ARIA, et respect de `prefers-reduced-motion`, qui coupe les animations et la rotation 3D.
- **Aucun cookie, aucun traceur.**
- **CV généré** depuis du HTML avec Playwright, pour garder un PDF d'une page où le texte reste sélectionnable par les logiciels de tri (ATS).

## Structure

```
public/               # ce qui est déployé sur Vercel
  index.html          # généré, ne pas modifier à la main
  vendor/             # three.js, qrcode-generator
  fonts/              # Bricolage Grotesque, JetBrains Mono
  cv/                 # CV en PDF
site_src/
  index.template.html # mise en page, styles, scène 3D
  build.py            # contenus (comparateur, compétences, veille, parcours) → site/index.html
cv_src/
  cv.html             # le CV
  render.py           # HTML → PDF (Playwright)
vercel.json           # site statique, servi depuis public/
```

## Lancer en local

```bash
npm install                      # icônes Simple Icons et polices
python3 site_src/build.py        # régénère public/index.html
cd public && python3 -m http.server 8000
```

Ouvre http://localhost:8000 (passe par ce serveur, la 3D ne se charge pas en ouvrant le fichier directement).

Pour régénérer le CV : `pip install playwright && python3 -m playwright install chromium`, puis `python3 cv_src/render.py https://my-best-sim-hjoq.vercel.app`.

---
Weame EL MOUTTAQUI · construit avec Claude Code
