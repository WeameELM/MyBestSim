import json
import pytest
from esim_agent.normalize import parse_data, parse_validity, parse_price, normalize
from esim_agent.checks import (check_unlimited_with_cap, check_price_changes, check_disappeared,
                               check_price_outliers, check_sanity, best_value, run_all)
from esim_agent.models import Offer
from esim_agent.__main__ import main


def offer(provider="A", data=10.0, days=30, price=10.0, cap=None):
    return Offer(provider, "JP", "x", data, cap, days, price)


@pytest.mark.parametrize("raw,expected", [
    ("10GB", (10.0, None)), ("10 Go", (10.0, None)), ("2048MB", (2.0, None)), ("1,5 Go", (1.5, None)),
    ("Unlimited", (None, None)), ("Illimité (3 Go/jour)", (None, 3.0)), ("1GB per day", (None, 1.0)),
])
def test_parse_data(raw, expected):
    assert parse_data(raw) == expected


def test_parse_data_invalid():
    with pytest.raises(ValueError):
        parse_data("beaucoup")


@pytest.mark.parametrize("raw,days", [("30 days", 30), ("15 jours", 15), ("1 semaine", 7), ("2 weeks", 14), (10, 10)])
def test_parse_validity(raw, days):
    assert parse_validity(raw) == days


@pytest.mark.parametrize("raw,eur", [("€4.50", 4.5), ("7,90 €", 7.9), ("$10.00", 9.2), ("£10", 11.7)])
def test_parse_price(raw, eur):
    assert parse_price(raw) == eur


def test_normalize_uppercases_country_and_keeps_key_stable():
    o = normalize({"provider": " B ", "country": "jp", "data": "10 Go", "validity": "30 jours", "price": "12,90 €"})
    assert o.country == "JP" and o.key == "B|JP|10|30" and o.price_per_gb == 1.29


def test_unlimited_with_cap_is_error():
    f = check_unlimited_with_cap([offer(data=None, cap=3.0), offer(data=None), offer()])
    assert [x.code for x in f] == ["UNLIMITED_WITH_CAP"] and f[0].level == "error"


def test_price_jump_detected_both_ways_but_not_small_changes():
    prev = [offer("A", price=10), offer("B", price=10), offer("C", price=10)]
    today = [offer("A", price=13.8), offer("B", price=6), offer("C", price=11)]
    assert sorted(x.offer_key[0] for x in check_price_changes(today, prev)) == ["A", "B"]


def test_disappeared_offer():
    f = check_disappeared([offer("A")], [offer("A"), offer("B")])
    assert len(f) == 1 and f[0].offer_key.startswith("B|")


def test_price_outlier_catches_mb_gb_mixup():
    offers = [offer("A", 10, price=10), offer("B", 10, price=12), offer("C", 10, price=11), offer("D", 0.01, price=10)]
    assert [x.offer_key[0] for x in check_price_outliers(offers)] == ["D"]


def test_sanity():
    codes = {x.code for x in check_sanity([offer(price=0), offer(days=0)])}
    assert codes == {"BAD_PRICE", "BAD_VALIDITY"}


def test_best_value_ignores_unlimited():
    assert best_value([offer("A", None, price=1), offer("B", 10, price=10), offer("C", 10, price=8)]).provider == "C"


def test_cli_on_sample_data(tmp_path, capsys):
    out = tmp_path / "r.json"
    assert main(["check", "--country", "jp", "--out", str(out), "--no-color"]) == 0
    report = json.loads(out.read_text())
    codes = sorted(f["code"] for f in report["findings"])
    assert codes == ["OFFER_GONE", "PRICE_JUMP", "UNLIMITED_WITH_CAP"]
    assert report["best_value"]["provider"] == "Fournisseur A"
    assert "14 offres normalisées" in capsys.readouterr().out


def test_cli_strict_fails_on_errors(tmp_path):
    assert main(["check", "--out", str(tmp_path / "r.json"), "--strict", "--no-color"]) == 1


def test_run_all_without_previous():
    assert run_all([offer()], None) == []
