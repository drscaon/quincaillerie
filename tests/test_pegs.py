"""The pegs and holes of the NIST task board: the catalogue at Factory's sizes, the drawn classes, the
geometry the engines get, and the insertion check (MuJoCo)."""

import numpy as np
import pytest
from pxr import Usd, UsdGeom

from quincaillerie.catalog import (
    PEG_HOLE_DEPTH,
    PEG_HOLE_HEIGHT,
    PEG_HOLE_SIDE,
    PEG_SHAPES,
    PEG_SIZES,
    RECT_PEGS,
    ROUND_PEGS,
    asset_name,
    peg_hole_mm,
    peg_key,
    round_peg_limits_mm,
)
from quincaillerie.generator import Part, catalog_parts, generate, resolve
from quincaillerie.pegs import block_mesh, block_pieces, peg_dimensions, rect_section, write_peg, write_peg_hole
from quincaillerie.scenes import peg_in_hole
from quincaillerie.variation import PegVariation, Sampler

# Factory's asset table: each peg at both ends of its tolerance, (tight, loose), mm
FACTORY_ROUND = {4: (3.996, 3.988), 8: (7.995, 7.986), 12: (11.994, 11.983), 16: (15.994, 15.983)}
FACTORY_RECT = {
    4: ((4, 4), (3.97, 3.97)),
    8: ((8, 7), (7.964, 6.910)),
    12: ((12, 8), (11.957, 7.910)),
    16: ((16, 10), (15.957, 9.910)),
}


def test_the_classes_are_factorys_tight_and_loose_pegs():
    """Factory's two pegs of each size are the limits of g6 (round), h9 and h11 (rectangular)."""
    for d, (tight, loose) in FACTORY_ROUND.items():
        assert round_peg_limits_mm(d) == pytest.approx((loose, tight), abs=1e-9)
    for d, ((b, h), (b_lo, h_lo)) in FACTORY_RECT.items():
        p = RECT_PEGS[d]
        assert (p["b"], p["h"]) == (b, h)
        assert (b - p["b_tol"], h - p["h_tol"]) == pytest.approx((b_lo, h_lo), abs=1e-9)


def test_every_peg_has_clearance_in_its_hole():
    for d in PEG_SIZES:
        assert ROUND_PEGS[d]["hole"] > round_peg_limits_mm(d)[1]
        w, t = RECT_PEGS[d]["hole"]
        assert w > RECT_PEGS[d]["b"] and t > RECT_PEGS[d]["h"]


def test_names_and_keys():
    assert asset_name("peg", "round_8") == "NIST_round_peg_8"
    assert asset_name("peg_hole", "rect_12") == "NIST_rect_hole_12"
    assert peg_key("rect_16") == ("rect", 16)
    assert peg_hole_mm("round_8") == (8.1, 8.1)
    for bad in ("round_5", "square_8", "8", ""):
        with pytest.raises(ValueError, match="unknown peg"):
            peg_key(bad)


def test_resolve_and_catalogue():
    assert resolve("peg", "rect_8", None, ["peg_hole"]) == [Part("peg", "rect_8"), Part("peg_hole", "rect_8")]
    for kwargs in (dict(length=40), dict(hole_class="H7"), dict(property_class="8.8")):
        with pytest.raises(ValueError, match="one size each"):
            resolve("peg", "round_8", **kwargs)
    with pytest.raises(ValueError, match="--with"):
        resolve("peg", "round_8", None, ["nut"])
    parts = catalog_parts()
    pegs = {p.key for p in parts if p.kind == "peg"}
    assert pegs == {f"{s}_{d}" for s in PEG_SHAPES for d in PEG_SIZES}
    assert pegs == {p.key for p in parts if p.kind == "peg_hole"}


def test_drawn_pegs_stay_within_their_classes():
    s = Sampler(seed=11)
    for d in PEG_SIZES:
        lo, hi = round_peg_limits_mm(d)
        rounds = [s.peg(f"round_{d}", "steel_plain") for _ in range(300)]
        dia = np.array([d + v.diameter_dmm for v in rounds])
        assert lo - 1e-9 <= dia.min() and dia.max() <= hi + 1e-9
        assert np.abs([v.length_dmm for v in rounds]).max() <= 0.3 + 1e-9
        rects = [s.peg(f"rect_{d}", "steel_plain") for _ in range(300)]
        p = RECT_PEGS[d]
        w = np.array([v.width_dmm for v in rects])
        t = np.array([v.thickness_dmm for v in rects])
        c = np.array([v.edge_chamfer_mm for v in rects])
        assert -p["b_tol"] - 1e-9 <= w.min() and w.max() <= 1e-9
        assert -p["h_tol"] - 1e-9 <= t.min() and t.max() <= 1e-9
        assert p["c"][0] - 1e-9 <= c.min() and c.max() <= p["c"][1] + 1e-9
        assert all(-0.25 - 1e-9 <= v.length_dmm <= 1e-9 for v in rects)
        assert all(v.diameter_dmm is None for v in rects)


def test_with_no_tolerance_a_peg_is_the_middle_of_its_classes():
    s = Sampler(seed=3, vary=())
    v = s.peg("round_8", "steel_plain")
    assert v.diameter_dmm == pytest.approx(-0.0095) and v.length_dmm == 0.0
    v = s.peg("rect_8", "steel_plain")
    assert (v.width_dmm, v.thickness_dmm, v.edge_chamfer_mm) == pytest.approx((-0.018, -0.045, 0.325))


def _read(path, name):
    st = Usd.Stage.Open(str(path))
    return st, st.GetDefaultPrim().GetAttribute(f"quincaillerie:{name}").Get()


def test_written_round_peg_carries_its_drawn_size(tmp_path):
    v = PegVariation(diameter_dmm=-0.010, length_dmm=0.2)
    info = write_peg(tmp_path / "peg.usda", "round_8", v=v)
    st, dia = _read(tmp_path / "peg.usda", "diameter")
    assert dia == pytest.approx(0.007990)
    assert _read(tmp_path / "peg.usda", "length")[1] == pytest.approx(0.0502)
    assert info["mass_g"] == pytest.approx(7850 * np.pi * 0.003995**2 * 0.0502 * 1e3, rel=0.01)
    hull = np.array(UsdGeom.Mesh(st.GetPrimAtPath(f"/{info['name']}/Collision/hull")).GetPointsAttr().Get())
    assert np.hypot(*hull[:, :2].T).max() <= 0.003995 + 1e-9  # never wider than drawn
    low = hull[hull[:, 2] < 1e-9]  # the end is chamfered C0.5
    assert np.hypot(*low[:, :2].T).max() == pytest.approx(0.003995 - 0.0005, abs=1e-7)


def test_written_rectangular_peg_carries_its_drawn_sizes(tmp_path):
    v = PegVariation(shape="rect", diameter_dmm=None, width_dmm=-0.02, thickness_dmm=-0.05, edge_chamfer_mm=0.3)
    info = write_peg(tmp_path / "peg.usda", "rect_8", v=v)
    assert _read(tmp_path / "peg.usda", "width")[1] == pytest.approx(0.00798)
    assert _read(tmp_path / "peg.usda", "thickness")[1] == pytest.approx(0.00695)
    dims = peg_dimensions("rect_8", v)
    area = dims["width"] * dims["thickness"] - 2 * dims["chamfer"] ** 2
    assert info["mass_g"] == pytest.approx(7850 * area * 0.05 * 1e3, rel=1e-3)
    sec = rect_section(0.008, 0.007, 0.0003)
    assert np.abs(sec).max(0) == pytest.approx((0.004, 0.0035))


@pytest.mark.parametrize("key", ["round_8", "rect_8", "rect_4"])
def test_the_hole_is_blind_and_never_narrower_than_drawn(tmp_path, key):
    shape, _ = peg_key(key)
    w, t = (x * 1e-3 for x in peg_hole_mm(key))
    side, H, D = PEG_HOLE_SIDE * 1e-3, PEG_HOLE_HEIGHT * 1e-3, PEG_HOLE_DEPTH * 1e-3
    pieces = block_pieces(shape, side, H, D, w, t)
    floor = pieces[0]
    assert floor[:, 2].max() == pytest.approx(H - D)  # the hole's floor
    for pts in pieces[1:]:
        assert pts[:, 2].min() == pytest.approx(H - D) and pts[:, 2].max() == pytest.approx(H)
        if shape == "round":
            assert np.hypot(*pts[:, :2].T).min() >= w / 2 - 1e-12
        else:  # outside the w x t rectangle
            inside = (np.abs(pts[:, 0]) < w / 2 - 1e-12) & (np.abs(pts[:, 1]) < t / 2 - 1e-12)
            assert not inside.any()
    V, _ = block_mesh(shape, side, H, D, w, t)
    assert V[:, :2].max() == pytest.approx(side / 2) and V[:, 2].max() == pytest.approx(H)
    info = write_peg_hole(tmp_path / "hole.usda", key)
    vol = side * side * H - (np.pi * w * w / 4 if shape == "round" else w * t) * D
    assert info["mass_g"] == pytest.approx(7850 * vol * 1e3, rel=2e-3)
    assert peg_in_hole(tmp_path / "hole.usda") == pytest.approx(H - D)


@pytest.mark.slow
def test_pegs_go_in_and_a_turned_rectangular_peg_does_not(tmp_path):
    """MuJoCo: every peg drops to its hole's floor; a rectangular peg turned by 10 degrees rests on top."""
    from quincaillerie.sim.checks import build_test_scenes, check_scene

    for key in ("round_4", "rect_8"):
        res = generate(resolve("peg", key, None, ["peg_hole"]), tmp_path, count=2, seed=1, scene=False)
        scenes = [s for s in build_test_scenes(res.out_dir) if s[1] == "peg_in_hole"]
        assert len(scenes) == (5 if key.startswith("rect") else 4)
        for name, kind, path, info in scenes:
            ok, msg, _ = check_scene(name, kind, path, info)
            assert ok, msg
