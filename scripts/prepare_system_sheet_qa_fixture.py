"""Offline browser QA only; never used in production."""
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"tests"))
from test_system_sheet_marketplace_ui import fixture_rows,Client
from system_sheet_marketplace_ui import select_pairs,render,inject
if __name__=="__main__":
    page=ROOT/"site/categories/system-toilet-sheets/index.html"
    pairs=select_pairs(list(fixture_rows()),Client())
    assert len(pairs)==5
    page.write_text(inject(page.read_text(encoding="utf-8"),render(pairs,"QA fixture")),encoding="utf-8")
