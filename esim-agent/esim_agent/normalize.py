"""Transforme les champs bruts des fournisseurs (texte libre, devises, langues) en Offer."""
from __future__ import annotations
import re
from typing import Optional
from .models import Offer

# Taux indicatifs : à remplacer par une source de taux du jour en production.
FX_TO_EUR = {"EUR": 1.0, "USD": 0.92, "GBP": 1.17}

_UNLIMITED = re.compile(r"\b(unlimited|illimit[ée]e?s?|ilimitad[oa]s?)\b", re.I)
_PER_DAY = re.compile(r"(\d+(?:[.,]\d+)?)\s*(gb|go|mb|mo)\s*(?:/|per|par)\s*(?:day|jour|j)\b", re.I)
_AMOUNT = re.compile(r"(\d+(?:[.,]\d+)?)\s*(gb|go|mb|mo)\b", re.I)


def _num(s: str) -> float:
    return float(s.replace(",", "."))


def _to_gb(value: float, unit: str) -> float:
    return value / 1024 if unit.lower() in ("mb", "mo") else value


def parse_data(raw: str) -> tuple[Optional[float], Optional[float]]:
    """Renvoie (data_gb, daily_cap_gb). data_gb=None signifie « illimité »."""
    raw = raw.strip()
    daily = _PER_DAY.search(raw)
    daily_cap = _to_gb(_num(daily.group(1)), daily.group(2)) if daily else None
    if _UNLIMITED.search(raw):
        return None, daily_cap
    if daily:
        # « 1 Go/jour » sans total : on ne connaît que le plafond journalier
        return None, daily_cap
    m = _AMOUNT.search(raw)
    if not m:
        raise ValueError(f"Volume de data illisible : {raw!r}")
    return _to_gb(_num(m.group(1)), m.group(2)), None


def parse_validity(raw: str | int) -> int:
    if isinstance(raw, int):
        return raw
    m = re.search(r"(\d+)\s*(d|days?|j|jours?|w|weeks?|semaines?)\b", raw, re.I)
    if not m:
        raise ValueError(f"Validité illisible : {raw!r}")
    n, unit = int(m.group(1)), m.group(2).lower()
    return n * 7 if unit.startswith(("w", "s")) else n


def parse_price(raw: str | float, currency: str | None = None) -> float:
    if isinstance(raw, (int, float)):
        return round(float(raw) * FX_TO_EUR[(currency or "EUR").upper()], 2)
    s = raw.strip()
    cur = currency
    if not cur:
        cur = "EUR" if "€" in s or "eur" in s.lower() else "USD" if "$" in s else "GBP" if "£" in s else "EUR"
    m = re.search(r"\d+(?:[.,]\d+)?", s)
    if not m:
        raise ValueError(f"Prix illisible : {raw!r}")
    return round(_num(m.group(0)) * FX_TO_EUR[cur.upper()], 2)


def normalize(raw: dict) -> Offer:
    data_gb, cap = parse_data(str(raw["data"]))
    return Offer(
        provider=raw["provider"].strip(),
        country=raw["country"].strip().upper(),
        name=raw.get("name", "").strip(),
        data_gb=data_gb,
        daily_cap_gb=cap,
        validity_days=parse_validity(raw["validity"]),
        price_eur=parse_price(raw["price"], raw.get("currency")),
        source_url=raw.get("source_url", ""),
    )
