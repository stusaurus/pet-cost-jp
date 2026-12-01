"""Only invoked in unpublished browser QA; fixture prices must never be deployed."""
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tests"))
from test_litter_marketplace_ui import fixture_pairs
from litter_marketplace_ui import inject, render

if __name__ == "__main__":
    for group in (None, "paper", "okara", "wood", "mineral"):
        page = ROOT / "site/categories/cat-litter" / (group or "") / "index.html"
        page.write_text(inject(page.read_text(encoding="utf-8"), render(fixture_pairs(include_packs=True, include_candidates=True), "QA fixture", group)), encoding="utf-8")
