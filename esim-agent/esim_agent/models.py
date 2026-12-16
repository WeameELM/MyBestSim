from __future__ import annotations
from dataclasses import dataclass, asdict
from typing import Optional


@dataclass(frozen=True)
class Offer:
    """Une offre eSIM, dans un format commun à tous les fournisseurs."""
    provider: str
    country: str               # code ISO 3166-1 alpha-2, ex. "JP"
    name: str
    data_gb: Optional[float]   # None = annoncée illimitée
    daily_cap_gb: Optional[float]  # plafond journalier (souvent caché derrière « illimité »)
    validity_days: int
    price_eur: float
    source_url: str = ""

    @property
    def key(self) -> str:
        """Identifiant stable pour comparer deux relevés."""
        data = "unl" if self.data_gb is None else f"{self.data_gb:g}"
        return f"{self.provider}|{self.country}|{data}|{self.validity_days}"

    @property
    def price_per_gb(self) -> Optional[float]:
        if not self.data_gb:
            return None
        return round(self.price_eur / self.data_gb, 2)

    def to_dict(self) -> dict:
        d = asdict(self)
        d["price_per_gb"] = self.price_per_gb
        return d
