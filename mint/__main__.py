"""python -m mint EDITION... [--cached]: fetch the numbers, then strike the cards into assets/."""
import json
import sys
from importlib import import_module
from pathlib import Path

ROOT = Path(__file__).parent.parent


def main(args):
    cached = "--cached" in args
    for name in (x for x in args if x != "--cached"):
        edition = import_module(f"mint.editions.{name}")
        store = ROOT / "mint" / "data" / f"{name}.json"
        numbers = json.loads(store.read_text()) if cached else edition.fetch()
        struck = dict(edition.cards(numbers))
        store.write_text(json.dumps(numbers, indent=1) + "\n")
        out = ROOT / "assets" / name
        out.mkdir(parents=True, exist_ok=True)
        for slug, card in struck.items():
            (out / f"{slug}.svg").write_text(card)


main(sys.argv[1:])
