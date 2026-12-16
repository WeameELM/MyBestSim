"""CLI : python -m esim_agent check --country JP"""
from __future__ import annotations
import argparse
import json
import sys
from pathlib import Path
from .normalize import normalize
from .checks import run_all, best_value

SAMPLE = Path(__file__).resolve().parent.parent / "data" / "sample"
GREEN, YELLOW, RED, RESET = "\033[32m", "\033[33m", "\033[31m", "\033[0m"


def load(path: Path) -> list:
    raws = json.loads(path.read_text(encoding="utf-8"))
    return [normalize(r) for r in raws]


def cmd_check(args) -> int:
    today_path = Path(args.today or SAMPLE / f"{args.country}_today.json")
    prev_path = Path(args.previous or SAMPLE / f"{args.country}_yesterday.json")
    today = [o for o in load(today_path) if o.country == args.country]
    previous = [o for o in load(prev_path) if o.country == args.country] if prev_path.exists() else []

    findings = run_all(today, previous)
    providers = sorted({o.provider for o in today})
    color = sys.stdout.isatty() and not args.no_color
    c = (lambda col, s: f"{col}{s}{RESET}") if color else (lambda col, s: s)

    print(f"{c(GREEN, '✓')} {len(providers)} fournisseurs · {len(today)} offres normalisées")
    for f in findings:
        mark = c(RED, "✗") if f.level == "error" else c(YELLOW, "!")
        print(f"{mark} {f.message}")
    best = best_value(today)
    if best:
        print(f"{c(GREEN, '✓')} Meilleur €/Go : {best.provider} · {best.price_per_gb:.2f} €/Go")

    report = {"country": args.country, "offers": [o.to_dict() for o in today],
              "findings": [f.to_dict() for f in findings],
              "best_value": best.to_dict() if best else None}
    Path(args.out).write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"→ {args.out}")
    return 1 if any(f.level == "error" for f in findings) and args.strict else 0


def cmd_extract(args) -> int:
    from .extract import extract_offers
    page = Path(args.page).read_text(encoding="utf-8")
    raws = extract_offers(page, args.country, args.url)
    Path(args.out).write_text(json.dumps(raws, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"{len(raws)} offres extraites → {args.out}")
    return 0


def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="esim_agent", description="Contrôle qualité d'offres eSIM")
    sub = p.add_subparsers(dest="cmd", required=True)
    ch = sub.add_parser("check", help="normaliser et contrôler un relevé d'offres")
    ch.add_argument("--country", default="JP")
    ch.add_argument("--today"); ch.add_argument("--previous")
    ch.add_argument("--out", default="rapport.json")
    ch.add_argument("--strict", action="store_true", help="code de sortie 1 s'il y a une erreur (pour la CI)")
    ch.add_argument("--no-color", action="store_true")
    ex = sub.add_parser("extract", help="extraire les offres d'une page avec Claude")
    ex.add_argument("--page", required=True); ex.add_argument("--country", required=True)
    ex.add_argument("--url", default=""); ex.add_argument("--out", default="offres_brutes.json")
    args = p.parse_args(argv)
    args.country = getattr(args, "country", "JP").upper()
    return {"check": cmd_check, "extract": cmd_extract}[args.cmd](args)


if __name__ == "__main__":
    raise SystemExit(main())
