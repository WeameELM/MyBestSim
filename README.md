# Candidature MyBestSim · Weame EL MOUTTAQUI

Candidature au stage **Développeur Agents IA & Data** chez MyBestSim (avril 2027, 6 mois).

| Dossier | Contenu |
|---|---|
| [`site/`](site) | Site de candidature, conçu pour l'occasion : un comparateur d'eSIM avec une carte eSIM en 3D (three.js), le CV en PDF et un QR code. Déployé sur Vercel. |
| [`esim-agent/`](esim-agent) | Agent qui extrait les offres eSIM avec Claude, les normalise et signale les anomalies (faux « illimité », sauts de prix, offres disparues). 27 tests, CI GitHub Actions. |
| `site_src/`, `cv_src/` | Sources du site (`python3 site_src/build.py`) et du CV (`python3 cv_src/render.py URL`). |

Construit avec Claude Code.
