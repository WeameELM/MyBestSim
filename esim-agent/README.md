# esim-agent

Un petit agent pour **fiabiliser les offres eSIM** avant de les montrer aux voyageurs.
Je l'ai construit pour ma candidature au stage *Développeur Agents IA & Data* chez MyBestSim, en partant de la mission « construire et fiabiliser les imports de données de nos fournisseurs eSIM : offres, prix, pays ».

```
$ python -m esim_agent check --country JP
✓ 3 fournisseurs · 14 offres normalisées
✗ Fournisseur C · « illimité » mais plafonné à 3 Go/jour
! Fournisseur B · 10 Go/30 j : prix +38% vs relevé précédent (12.90 € → 17.80 €)
! Fournisseur B · 50 Go/30 j : offre disparue
✓ Meilleur €/Go : Fournisseur A · 0.99 €/Go
→ rapport.json
```

## Ce qu'il fait

| Étape | Fichier | Rôle |
|---|---|---|
| 1. Extraire | `esim_agent/extract.py` | Claude lit la page d'un fournisseur et renvoie les offres en JSON brut (optionnel) |
| 2. Normaliser | `esim_agent/normalize.py` | « 10GB », « 10 Go », « 2048MB », « $12.50 », « 9,90 € », « 1 semaine » → un format unique en € |
| 3. Contrôler | `esim_agent/checks.py` | Signale les « illimité » plafonnés, les sauts de prix, les offres disparues, les prix au Go aberrants (erreur Mo/Go, devise) |
| 4. Rapporter | `esim_agent/__main__.py` | Résumé lisible + `rapport.json` ; `--strict` fait échouer la CI s'il y a une erreur |

**Le choix principal :** l'IA ne sert qu'à *lire* des pages hétérogènes. Tout ce qui touche aux chiffres (conversion, comparaison, alertes) est **déterministe et testé**. Un modèle peut se tromper sur un prix, un test non.

## Lancer

```bash
python -m esim_agent check --country JP   # sur les données d'exemple
python -m pytest -q                       # 27 tests
```

Extraction avec Claude (nécessite une clé API) :
```bash
pip install anthropic
export ANTHROPIC_API_KEY=...
python -m esim_agent extract --page page_fournisseur.txt --country JP --url https://...
python -m esim_agent check --today offres_brutes.json --previous hier.json
```

## Limites assumées (V1)

- Les données de `data/sample/` sont **fictives** (fournisseurs A, B, C).
- Les taux de change sont fixes ; en production, il faudrait une source quotidienne.
- La récupération des pages n'est pas incluse : il faut respecter les CGU et le robots.txt de chaque fournisseur, ou mieux, passer par leurs flux partenaires.

## Prochaines étapes

Brancher les flux partenaires · stocker l'historique (Supabase/Postgres) · alertes Slack/n8n · lancement planifié chaque nuit avec GitHub Actions.

---
Weame EL MOUTTAQUI · construit avec Claude Code
