"""MuJoCo checks on a few assets (the whole catalogue runs in CI's sim job)."""

import numpy as np
import pytest

pytest.importorskip("mujoco")

from quincaillerie.catalog import CELLS  # noqa: E402
from quincaillerie.sim.checks import build_test_scenes, check_insertion, check_scene, insertion, inventory  # noqa: E402


@pytest.fixture(scope="module")
def scenes(small_set):
    return {name: (kind, path, info) for name, kind, path, info in build_test_scenes(small_set.out_dir)}


@pytest.mark.slow
@pytest.mark.parametrize("name", ["drop_ISO7089_M4", "drop_Cell_AA", "holder_AA", "seated_AA", "nut_on_screw_M4"])
def test_gravity(scenes, name):
    kind, path, info = scenes[name]
    ok, msg, _ = check_scene(name, kind, path, info)
    assert ok, msg


@pytest.mark.parametrize("reverse", [False, True])
def test_insertion_aa(small_set, reverse):
    inv = inventory(small_set.out_dir)
    r = insertion(inv["Cell_AA"]["file"], inv["Holder_AA"]["file"], "AA", reverse)
    ok, msg = check_insertion(r)
    assert ok, msg
    assert r["polarity"] == ("reversed" if reverse else "correct")


@pytest.fixture(scope="module")
def cell_and_holder(tmp_path_factory):
    from quincaillerie.batteries import write_cell, write_holder

    out = tmp_path_factory.mktemp("cells")

    def files(fmt):
        cell, holder = str(out / f"Cell_{fmt}.usda"), str(out / f"Holder_{fmt}.usda")
        write_cell(cell, fmt)
        write_holder(holder, fmt)
        return cell, holder

    return files


@pytest.mark.parametrize("fmt", ["D", "18650", "9V"])
def test_a_light_push_inserts_a_cell(cell_and_holder, fmt):
    # stout or long cells: on its way in the far end must pass over the + contact, not through it
    r = insertion(*cell_and_holder(fmt), fmt)
    ok, msg = check_insertion(r)
    assert ok, msg
    assert r["hand_N"] < 2 * CELLS[fmt]["F"]  # the spring is all that resists


@pytest.mark.parametrize("fmt", ["D", "9V"])
def test_the_hand_does_not_force_a_cell_in(cell_and_holder, fmt, monkeypatch):
    from quincaillerie.sim import checks

    keys = checks.insertion_keys(fmt)
    aimed = [(t, np.asarray(p) + (3.0, 0, 0), tilt) for t, p, tilt in keys["keys"]]  # 2 mm into the + contact
    monkeypatch.setattr(checks, "insertion_keys", lambda name: dict(keys, keys=aimed))
    r = insertion(*cell_and_holder(fmt), fmt)
    assert not r["seated"] and not check_insertion(r)[0]
    assert r["hand_N"] <= r["hand_max_N"] == 3 * CELLS[fmt]["F"]


@pytest.mark.slow
def test_a_scene_of_simple_fasteners_settles(tmp_path):
    from quincaillerie import generate, resolve
    from quincaillerie.sim.checks import build_test_scenes, settle_scene

    parts = resolve("screw", "M6", 12, ["nut", "washer"])
    res = generate(parts, str(tmp_path), "pile", count=30, detail="low", collider="simple", seed=2)
    ok, msg, _ = settle_scene(res.scene)
    assert ok, msg
    # a nut does not hold on a screw by simple colliders: no such test scene is built
    assert not any(kind == "nut_on_screw" for _, kind, _, _ in build_test_scenes(res.out_dir))
