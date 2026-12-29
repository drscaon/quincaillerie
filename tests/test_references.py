"""Every asset has reference values (tests/golden/every.json), so that no release changes one unseen."""

import json
from pathlib import Path

from quincaillerie import catalog
from quincaillerie.generator import catalog_parts


def asset_name(part) -> str:
    hole = getattr(part, "hole_class", None)
    return catalog.asset_name(part.kind, part.key, getattr(part, "length", None), *([hole] if hole else []))


def test_every_asset_has_a_reference():
    cases = json.loads((Path(__file__).parent / "golden" / "cases.json").read_text(encoding="utf-8"))
    names = sorted(cases["every"]["names"])
    # missing: add it to "every" in cases.json, then PRIMVARIA_GOLDEN_UPDATE=1 pytest tests/test_golden.py
    assert names == sorted(asset_name(p) for p in catalog_parts())
