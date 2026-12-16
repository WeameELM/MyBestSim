"""Extraction d'offres depuis une page fournisseur avec Claude (optionnel).

Nécessite : pip install anthropic, et la variable ANTHROPIC_API_KEY.
Le modèle renvoie du JSON brut ; normalize() fait ensuite le travail déterministe et testé.
Respecte les CGU et le robots.txt de chaque fournisseur, et garde une fréquence faible.
"""
from __future__ import annotations
import json
import os

PROMPT = """Tu extrais les offres eSIM d'une page web pour le pays {country}.
Renvoie UNIQUEMENT un tableau JSON. Chaque élément :
{{"provider": str, "country": "{country}", "name": str, "data": str (tel qu'écrit, ex. "10 GB" ou "Unlimited (3GB/day)"),
 "validity": str (ex. "30 days"), "price": str (avec la devise, ex. "$12.50"), "source_url": "{url}"}}
N'invente rien : si une information manque, ignore l'offre.

Page :
{page}"""


def extract_offers(page_text: str, country: str, url: str, model: str = "claude-sonnet-4-5") -> list[dict]:
    import anthropic  # import local : l'agent marche sans, en mode hors ligne
    client = anthropic.Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])
    msg = client.messages.create(
        model=os.environ.get("ESIM_AGENT_MODEL", model),
        max_tokens=4000,
        messages=[{"role": "user", "content": PROMPT.format(country=country, url=url, page=page_text[:60000])}],
    )
    text = "".join(b.text for b in msg.content if getattr(b, "type", "") == "text").strip()
    start, end = text.find("["), text.rfind("]")
    return json.loads(text[start:end + 1]) if start != -1 else []
