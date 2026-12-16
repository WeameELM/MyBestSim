"""Contrôles qualité : ce qui doit être vérifié avant d'afficher une offre aux visiteurs."""
from __future__ import annotations
from dataclasses import dataclass
from statistics import median
from .models import Offer


@dataclass
class Finding:
    level: str      # "error" | "warning"
    code: str
    offer_key: str
    message: str

    def to_dict(self) -> dict:
        return self.__dict__.copy()


def check_unlimited_with_cap(offers: list[Offer]) -> list[Finding]:
    """« Illimité » avec un plafond journalier : à afficher clairement, sinon c'est trompeur."""
    return [
        Finding("error", "UNLIMITED_WITH_CAP", o.key,
                f"{o.provider} · « illimité » mais plafonné à {o.daily_cap_gb:g} Go/jour")
        for o in offers if o.data_gb is None and o.daily_cap_gb
    ]


def check_price_changes(today: list[Offer], previous: list[Offer], threshold: float = 0.25) -> list[Finding]:
    prev = {o.key: o for o in previous}
    out = []
    for o in today:
        p = prev.get(o.key)
        if p and p.price_eur > 0:
            delta = (o.price_eur - p.price_eur) / p.price_eur
            if abs(delta) >= threshold:
                out.append(Finding("warning", "PRICE_JUMP", o.key,
                                   f"{o.provider} · {_label(o)} : prix {delta:+.0%} vs relevé précédent "
                                   f"({p.price_eur:.2f} € → {o.price_eur:.2f} €)"))
    return out


def check_disappeared(today: list[Offer], previous: list[Offer]) -> list[Finding]:
    now = {o.key for o in today}
    return [Finding("warning", "OFFER_GONE", p.key, f"{p.provider} · {_label(p)} : offre disparue")
            for p in previous if p.key not in now]


def check_price_outliers(offers: list[Offer], factor: float = 3.0) -> list[Finding]:
    """Prix au Go très loin de la médiane : souvent une erreur d'import (Mo/Go, devise…)."""
    ppg = [o.price_per_gb for o in offers if o.price_per_gb]
    if len(ppg) < 3:
        return []
    med = median(ppg)
    return [Finding("warning", "PRICE_OUTLIER", o.key,
                    f"{o.provider} · {_label(o)} : {o.price_per_gb:.2f} €/Go, médiane {med:.2f} €/Go")
            for o in offers if o.price_per_gb and (o.price_per_gb > med * factor or o.price_per_gb < med / factor)]


def check_sanity(offers: list[Offer]) -> list[Finding]:
    out = []
    for o in offers:
        if o.price_eur <= 0:
            out.append(Finding("error", "BAD_PRICE", o.key, f"{o.provider} · prix nul ou négatif"))
        if not 1 <= o.validity_days <= 365:
            out.append(Finding("error", "BAD_VALIDITY", o.key, f"{o.provider} · validité de {o.validity_days} jours"))
    return out


def best_value(offers: list[Offer]) -> Offer | None:
    ranked = [o for o in offers if o.price_per_gb]
    return min(ranked, key=lambda o: o.price_per_gb) if ranked else None


def run_all(today: list[Offer], previous: list[Offer] | None = None) -> list[Finding]:
    f = check_sanity(today) + check_unlimited_with_cap(today) + check_price_outliers(today)
    if previous:
        f += check_price_changes(today, previous) + check_disappeared(today, previous)
    return f


def _label(o: Offer) -> str:
    data = "illimité" if o.data_gb is None else f"{o.data_gb:g} Go"
    return f"{data}/{o.validity_days} j"
