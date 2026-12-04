"""Dowel pins (ISO 8734) and their blocks: the catalogue, the drawn fit, the geometry the engines get,
and the insertion check (MuJoCo)."""

import numpy as np
import pytest
from pxr import Usd, UsdGeom

from quincaillerie.catalog import (
    DEFAULT_HOLE_CLASS,
    DEFAULT_PIN_LENGTH,
    HOLE_CLASSES,
    PIN_LENGTHS,
    PINS,
    asset_name,
    hole_limits_mm,
    iso286_step,
    pin_limits_mm,
)
from quincaillerie.dowels import block_dimensions, hole_sectors, pin_dimensions, pin_profile, write_pin, write_pin_block
from quincaillerie.generator import Part, catalog_parts, generate, resolve
from quincaillerie.scenes import pin_in_hole
from quincaillerie.variation import BlockVariation, PinVariation, Sampler


def test_default_lengths_are_standard_lengths_the_diameter_is_made_in():
    for d, p in PINS.items():
        length = DEFAULT_PIN_LENGTH[d]
        assert length in PIN_LENGTHS and p["lengths"][0] <= length <= p["lengths"][1], d
        # three times the diameter, the nearest standard length
        assert abs(length - 3 * d) == min(abs(x - 3 * d) for x in PIN_LENGTHS), d


def test_iso286_steps_and_limits():
    assert iso286_step(3) == (0, 3) and iso286_step(4) == (3, 6) and iso286_step(20) == (18, 30)
    assert pin_limits_mm(6) == pytest.approx((6.004, 6.012))
    assert hole_limits_mm(20, "H7") == pytest.approx((20.0, 20.021))
    assert hole_limits_mm(10, "G7") == pytest.approx((10.005, 10.020))
    assert hole_limits_mm(4, "F8") == pytest.approx((4.010, 4.028))


def test_names():
    assert asset_name("pin", "6") == "ISO8734_6x18"
    assert asset_name("pin", "6", 30) == "ISO8734_6x30"
    assert asset_name("pin_block", "6") == f"PinBlock_6{DEFAULT_HOLE_CLASS}"
    assert asset_name("pin_block", "6", hole_class="H7") == "PinBlock_6H7"


def test_resolve():
    parts = resolve("pin", "8", 40, ["pin_block"], hole_class="H7")
    assert parts == [Part("pin", "8", 40.0), Part("pin_block", "8", hole_class="H7")]
    with pytest.raises(ValueError, match="pin length 41"):
        resolve("pin", "8", 41)
    with pytest.raises(ValueError, match="pin length 100"):
        resolve("pin", "8", 100)  # an 8 mm pin is 18 to 80 mm long
    with pytest.raises(ValueError, match="unknown pin diameter"):
        resolve("pin", "7")
    with pytest.raises(ValueError, match="hole-class"):
        resolve("pin", "8", hole_class="H7")
    with pytest.raises(ValueError, match="hole-class"):
        resolve("screw", "M8", hole_class="H7")
    with pytest.raises(ValueError, match="block has no length"):
        resolve("pin_block", "8", 30)


def test_the_catalogue_has_a_pin_and_a_block_per_diameter():
    parts = catalog_parts()
    assert sum(p.kind == "pin" for p in parts) == len(PINS) == sum(p.kind == "pin_block" for p in parts)


@pytest.mark.parametrize("hole_class", HOLE_CLASSES)
def test_the_drawn_fit_is_the_class_fit(hole_class):
    """F8 lets nearly every m6 pin in; H7 and G7 overlap with m6: some pins need a press."""
    s = Sampler(seed=3)
    gaps = np.array(
        [s.pin_block(6, hole_class, "steel_plain").hole_dmm - s.pin(6, "steel_plain").diameter_dmm for _ in range(2000)]
    )
    share = (gaps < 0).mean()
    expected = {"H7": (0.55, 0.78), "G7": (0.25, 0.42), "F8": (0.0, 0.04)}[hole_class]
    assert expected[0] <= share <= expected[1], share


def test_nominal_parts_take_the_middle_of_their_class():
    s = Sampler(seed=1, vary=())
    assert s.pin(6, "steel_plain").diameter_dmm == pytest.approx(0.008)
    assert s.pin_block(6, "F8", "steel_plain").hole_dmm == pytest.approx(0.019)


def test_pin_profile_is_closed_and_crowned():
    prof = pin_profile(6.0, 18.0, 1.2, 0.6)
    assert prof[0].tolist() == [0.0, 0.0] and prof[-1][0] == pytest.approx(0.0) and prof[-1][1] == pytest.approx(18.0)
    assert prof[:, 0].max() == pytest.approx(3.0)
    assert prof[1][0] == pytest.approx(3.0 - 1.2 * np.tan(np.radians(15)))
    # DIN 6325: the crowned end takes 0.6 mm of the length, on a sphere of radius d
    end = prof[3:]
    assert end[0].tolist() == pytest.approx([3.0, 17.4])
    on_sphere = np.hypot(end[1:, 0], end[1:, 1] - (18.0 - 6.0))
    assert on_sphere == pytest.approx(6.0)
    # convex: the radius falls and the height rises all the way to the tip, the line tangent to the sphere
    assert np.all(np.diff(end[:, 0]) < 0) and np.all(np.diff(end[:, 1]) > 0)
    line, radius = end[1] - end[0], end[1] - np.array([0.0, 12.0])
    assert line @ radius == pytest.approx(0.0, abs=1e-9)


@pytest.mark.parametrize("d", list(PINS))
def test_every_crown_is_about_a_tenth_of_the_diameter(d):
    assert 0.08 * d <= PINS[d]["crown"] <= 0.11 * d
    prof = pin_profile(float(d), 3.0 * d, PINS[d]["c"], PINS[d]["crown"])
    assert np.all(np.diff(prof[3:, 0]) < 0)


def test_hole_sectors_never_close_the_hole_and_stay_in_the_block():
    side, T, hole = 0.024, 0.009, 0.006019
    for pts in hole_sectors(side, T, hole):
        # the nearest point of each convex piece to the axis: on its inner chord, at the hole's radius
        P = pts[:, :2]
        a, b = P[0], P[5]  # the two inner corners, at z = 0 (five points per side: see hole_sectors)
        t = np.clip(-a @ (b - a) / ((b - a) @ (b - a)), 0, 1)
        assert np.linalg.norm(a + t * (b - a)) >= hole / 2 - 1e-12
        assert np.abs(P).max() <= side / 2 + 1e-12


def _read(path, name):
    st = Usd.Stage.Open(str(path))
    return st, st.GetDefaultPrim().GetAttribute(f"quincaillerie:{name}").Get()


def test_written_pin_and_block_carry_their_drawn_sizes(tmp_path):
    v = PinVariation(diameter_dmm=0.010, length_dmm=-0.2)
    info = write_pin(tmp_path / "pin.usda", 6, 18, v=v)
    st, dia = _read(tmp_path / "pin.usda", "diameter")
    assert dia == pytest.approx(0.006010)
    assert info["mass_g"] == pytest.approx(7850 * np.pi * 0.003005**2 * 0.0178 * 1e3, rel=0.05)
    hull = UsdGeom.Mesh(st.GetPrimAtPath(f"/{info['name']}/Collision/hull")).GetPointsAttr().Get()
    r = np.hypot(*np.array(hull)[:, :2].T)
    assert r.max() <= 0.003005 + 1e-9  # never wider than drawn
    bv = BlockVariation(hole_class="H7", hole_dmm=0.004)
    write_pin_block(tmp_path / "block.usda", 6, "H7", v=bv)
    _, hole = _read(tmp_path / "block.usda", "holeDiameter")
    assert hole == pytest.approx(0.006004)
    assert block_dimensions(6, bv)[:2] == pytest.approx((0.024, 0.009))
    # the pin has interference: it rests on its chamfer at the hole's entry, not on the floor
    z = pin_in_hole(tmp_path / "pin.usda", tmp_path / "block.usda")
    ch = BlockVariation().hole_chamfer_mm * 1e-3  # where the hole's entry chamfer ends
    assert 0.009 - ch - 0.0012 < z < 0.009 - ch
    assert pin_dimensions(6, 18, v)[2] == pytest.approx(0.0012)


@pytest.mark.slow
def test_pins_go_in_or_stop_as_their_fit_says(tmp_path):
    """MuJoCo: with clearance the pin drops through to the floor, with interference it stops at the
    entry (both outcomes in one H7 set)."""
    from quincaillerie.sim.checks import build_test_scenes, check_scene

    res = generate(resolve("pin", "6", None, ["pin_block"], hole_class="H7"), tmp_path, count=3, seed=1)
    scenes = [s for s in build_test_scenes(res.out_dir) if s[1] == "pin_in_block"]
    outcomes = set()
    for name, kind, path, info in scenes:
        ok, msg, _ = check_scene(name, kind, path, info)
        assert ok, msg
        outcomes.add(info["clearance"] >= 0)
    assert outcomes == {True, False}


def test_the_hole_has_a_45_degree_entry_chamfer(tmp_path):
    """Drawn across 0.2 to 0.4 mm (dowel hole design guides); the collision pieces follow it and
    stay convex, the hole below it keeps its drawn diameter."""
    s = Sampler(seed=5)
    drawn = [s.pin_block(6, "F8", "steel_plain").hole_chamfer_mm for _ in range(300)]
    assert 0.2 <= min(drawn) and max(drawn) <= 0.4 and max(drawn) - min(drawn) > 0.15
    assert Sampler(seed=5, vary=()).pin_block(6, "F8", "steel_plain").hole_chamfer_mm == pytest.approx(0.3)
    side, T, hole, ch = 0.024, 0.009, 0.006019, 0.0003
    for pts in hole_sectors(side, T, hole, chamfer=ch):
        top = pts[np.isclose(pts[:, 2], T)]
        inner_top = np.hypot(top[:, 0], top[:, 1]).min()
        assert inner_top >= hole / 2 + ch - 1e-12  # the chamfer opens the hole by ch on top
        below = pts[pts[:, 2] < T - ch + 1e-12]
        assert np.hypot(below[:, 0], below[:, 1]).min() >= hole / 2 - 1e-12
    v = BlockVariation(hole_class="F8", hole_dmm=0.019, hole_chamfer_mm=0.35)
    write_pin_block(tmp_path / "b.usda", 6, "F8", v=v)
    _, ch_file = _read(tmp_path / "b.usda", "holeChamfer")
    assert ch_file == pytest.approx(0.00035)
