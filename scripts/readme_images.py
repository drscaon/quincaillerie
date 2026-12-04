"""Build the README images: logo, fastener, dowel pin, NIST peg and cell renders, GitHub social preview.

Development tool, not part of the package. Needs the dev extras, MuJoCo (loose parts are dropped in
MuJoCo so that they rest as they would), cairosvg for the logo PNG, and Blender as a Python module
(`pip install bpy`, Python 3.13) for the Cycles renders:

    python scripts/readme_images.py [--samples 128] [--out docs/images] [--only fasteners,dowels,pegs,cells,social]
"""

from __future__ import annotations

import argparse
import os
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np

from quincaillerie import catalog_parts, generate
from quincaillerie.catalog import CELLS, DEFAULT_HOLE_CLASS, DEFAULT_PIN_LENGTH, METRIC, SIZES
from quincaillerie.materials import FINISHES
from quincaillerie.scenes import add_ref, new_scene, origin_for, peg_in_hole, pin_in_hole, place_seated, save
from quincaillerie.usd import place, qmul, quat_axis_angle

HERE = Path(__file__).resolve().parent
MM = 1e-3


def settle(scene_path, seconds=1.5, dt=2e-4):
    """Drop the scene in MuJoCo and write the resting poses back into it (loose parts only)."""
    import mujoco
    from pxr import Usd

    from quincaillerie.sim.mujoco_model import convert

    st = Usd.Stage.Open(str(scene_path))
    xml = convert(
        st,
        options=f'<option timestep="{dt}" integrator="implicitfast" cone="elliptic"/>',
        default='<default><geom solref="0.002 1" solimp="0.95 0.99 0.0002" condim="4"/></default>',
    )
    m = mujoco.MjModel.from_xml_string(xml)
    d = mujoco.MjData(m)
    for _ in range(int(seconds / dt)):
        mujoco.mj_step(m, d)
    for i in range(1, m.nbody):
        p = st.GetPrimAtPath(f"/World/{m.body(i).name}")
        if p and m.body_jntnum[i] and m.jnt_type[m.body_jntadr[i]] == 0:  # free bodies only
            place(p, d.xpos[i], d.xquat[i])
    st.GetRootLayer().Save()


def fasteners_scene(assets, path):
    """Every size: a screw standing on its head with a washer and a nut; in front, loose parts."""
    loose = new_scene(path.with_name("loose.usda"))
    st = new_scene(path)
    x = -0.150
    for i, s in enumerate(SIZES):
        t = METRIC[s]
        fin = FINISHES[i % len(FINISHES)]
        k, P, h = t["k"] * MM, t["P"] * MM, t["washer"][2] * MM
        L = [p for p in os.listdir(assets) if p.startswith(f"ISO4017_{s}x")][0]
        add_ref(st, f"screw_{s}", assets / L, (x, 0.012, 0), quat_axis_angle((0, 0, 1), 0.3 * i), fin)
        add_ref(st, f"washer_{s}", assets / f"ISO7089_{s}.usda", (x, 0.012, k), (1, 0, 0, 0), fin)
        phi = 0.5 + 0.4 * i  # a nut turned by phi sits P phi / 2 pi higher on a right-hand thread
        n = int(np.ceil(h / P)) + 2 + i % 3
        add_ref(
            st,
            f"nut_{s}",
            assets / f"ISO4032_{s}.usdc",
            (x, 0.012, k + n * P + P * phi / (2 * np.pi)),
            quat_axis_angle((0, 0, 1), phi),
            fin,
        )
        rng = np.random.default_rng(i)
        # in front of the assembly, clear of its washer: a loose nut, then a loose washer
        r_nut, r_washer = t["s"] / np.sqrt(3) * MM, t["washer"][1] / 2 * MM
        y_nut = min(-0.018, 0.012 - r_washer - r_nut - 0.003)
        y_washer = min(-0.036, y_nut - r_nut - r_washer - 0.003)
        add_ref(
            loose,
            f"lnut_{s}",
            assets / f"ISO4032_{s}.usdc",
            (x - 0.004, y_nut, 0.003),
            quat_axis_angle((0, 0, 1), rng.uniform(0, 6)),
            fin,
        )
        add_ref(
            loose,
            f"lwasher_{s}",
            assets / f"ISO7089_{s}.usda",
            (x + 0.006, y_washer, 0.003),
            (1, 0, 0, 0),
            FINISHES[(i + 2) % 6],
        )
        x += max(t["washer"][1], 12) * MM + 0.011
    # lying in front: a socket head cap screw (ISO 4762) and a bolt with its plain shank (ISO 4014)
    loose_screws = (("M10", "black_oxide", "ISO4762"), ("M8", "brass", "ISO4014"), ("M6", "stainless_a2", "ISO4762"))
    for j, (s, fin, std) in enumerate(loose_screws):
        L = [p for p in os.listdir(assets) if p.startswith(f"{std}_{s}x")][0]
        q = qmul(quat_axis_angle((0, 0, 1), 0.25 - 0.35 * j), quat_axis_angle((0, 1, 0), np.pi / 2))
        add_ref(loose, f"lscrew_{s}", assets / L, (-0.11 + 0.065 * j, -0.075, 0.012), q, fin)
    save(loose)
    settle(path.with_name("loose.usda"))
    st.GetRootLayer().subLayerPaths.append("./loose.usda")  # the settled loose parts
    return save(st)


def dowels_scene(assets, path):
    """Five pin diameters, 3 to 20 mm: a block with its pin standing in the hole; in front, the
    same pins lying."""
    loose = new_scene(path.with_name("loose_pins.usda"))
    st = new_scene(path)
    x = -0.112
    for i, d in enumerate((3, 5, 8, 12, 20)):
        pin = assets / f"ISO8734_{d}x{DEFAULT_PIN_LENGTH[d]}.usda"
        block = assets / f"PinBlock_{d}{DEFAULT_HOLE_CLASS}.usda"
        side = 4 * d * MM
        y = 0.02 + side / 2
        yaw = quat_axis_angle((0, 0, 1), 0.15 * (i % 3) - 0.15)
        add_ref(st, f"block_{d}", block, (x + side / 2, y, 0), yaw, "black_oxide")
        add_ref(st, f"pin_{d}", pin, (x + side / 2, y, pin_in_hole(pin, block)), (1, 0, 0, 0), "steel_plain")
        lie = qmul(quat_axis_angle((0, 0, 1), 0.3 - 0.06 * i), quat_axis_angle((0, 1, 0), np.pi / 2))
        add_ref(loose, f"lpin_{d}", pin, (x + side / 2, -0.03, d * MM), lie, ("steel_plain", "stainless_a2")[i % 2])
        x += side + 0.008
    save(loose)
    settle(path.with_name("loose_pins.usda"))
    st.GetRootLayer().subLayerPaths.append("./loose_pins.usda")
    return save(st)


def pegs_scene(assets, path):
    """The NIST task board pegs: at the back the round ones standing in their blocks, in the middle
    row the rectangular ones; in front, the same pegs lying."""
    loose = new_scene(path.with_name("loose_pegs.usda"))
    st = new_scene(path)
    side, gap = 0.040, 0.012
    for row, (shape, y) in enumerate((("round", 0.105), ("rect", 0.045))):
        for i, d in enumerate((4, 8, 12, 16)):
            x = -1.5 * (side + gap) + i * (side + gap)
            block = assets / f"NIST_{shape}_hole_{d}.usda"
            peg = assets / f"NIST_{shape}_peg_{d}.usda"
            yaw = quat_axis_angle((0, 0, 1), 0.08 * ((i + row) % 3) - 0.08)
            add_ref(st, f"block_{shape}_{d}", block, (x, y, 0), yaw, "black_oxide")
            add_ref(st, f"peg_{shape}_{d}", peg, (x, y, peg_in_hole(block)), yaw, "steel_plain")
            k = 2 * i + row
            lie = qmul(quat_axis_angle((0, 0, 1), 1.35 + 0.05 * (k % 3)), quat_axis_angle((0, 1, 0), np.pi / 2))
            fin = ("steel_plain", "stainless_a2")[k % 2]
            add_ref(loose, f"lpeg_{shape}_{d}", peg, (-0.091 + 0.026 * k, -0.035, 0.012), lie, fin)
    save(loose)
    settle(path.with_name("loose_pegs.usda"))
    st.GetRootLayer().subLayerPaths.append("./loose_pegs.usda")
    return save(st)


def lay(st, prim_name, asset_file, pos, quat=(1, 0, 0, 0), finish=None):
    """add_ref, then the part moved up or down until its lowest point touches the floor (z = 0).
    The x and y of ``pos`` and the orientation are kept; the z of ``pos`` does not matter."""
    from pxr import Usd, UsdGeom

    x = add_ref(st, prim_name, asset_file, pos, quat, finish)
    cache = UsdGeom.BBoxCache(Usd.TimeCode.Default(), [UsdGeom.Tokens.default_, UsdGeom.Tokens.render])
    low = cache.ComputeWorldBound(x.GetPrim()).ComputeAlignedRange().GetMin()[2]
    place(x, (pos[0], pos[1], pos[2] - low), quat)
    return x


def cells_scene(assets, path):
    """Cells standing in a row; behind, holders with their cell seated."""
    st = new_scene(path)
    up = quat_axis_angle((0, 1, 0), -np.pi / 2)  # cell axis x -> z: standing on its - end
    x = -0.125
    for i, n in enumerate(["AAA", "AA", "CR123A", "18650", "21700", "C", "D"]):
        c = CELLS[n]
        r = c["d"] / 2 * MM
        q = qmul(quat_axis_angle((0, 0, 1), -1.35 + 0.15 * i), up)
        centre = (x + r, -0.080 + 0.004 * (i % 2), c["L"] / 2 * MM)
        lay(st, f"cell_{n}", assets / f"Cell_{n}.usda", origin_for(centre, q, r), q)
        x += c["d"] * MM + 0.008
    lay(
        st,
        "cell_9V",
        assets / "Cell_9V.usda",
        origin_for((x + 0.012, -0.078, 0.0485 / 2), qmul(quat_axis_angle((0, 0, 1), -0.35), up), 0.0175 / 2),
        qmul(quat_axis_angle((0, 0, 1), -0.35), up),
    )
    lay(st, "cell_CR2032", assets / "Cell_CR2032.usda", (x + 0.045, -0.090, 0.0), quat_axis_angle((0, 0, 1), 0.4))
    lay(st, "cell_LR44", assets / "Cell_LR44.usda", (x + 0.052, -0.065, 0.0027), quat_axis_angle((0, 0, 1), 0.1))
    flip = qmul(quat_axis_angle((0, 0, 1), 1.2), quat_axis_angle((1, 0, 0), np.pi))
    lay(st, "cell_CR2032_b", assets / "Cell_CR2032.usda", (x + 0.072, -0.085, 0.0016), flip)
    for n, (hx, hy, yaw) in {
        "AA": (-0.085, 0.010, 0.10),
        "18650": (-0.005, 0.012, 0.05),
        "9V": (0.082, 0.012, -0.05),
        "CR2032": (0.150, 0.0, 0.30),
    }.items():
        add_ref(st, f"holder_{n}", assets / f"Holder_{n}.usda", (hx, hy, 0), quat_axis_angle((0, 0, 1), yaw))
        place_seated(st, f"holder_{n}", f"seated_{n}", assets / f"Cell_{n}.usda", n, (hx, hy, 0), yaw)
    return save(st)


def showcase_scene(assets, path):
    """One of everything, in a wide row for the social preview: screws with washers and nuts, loose
    nuts and washers, standing cells, cells seated in their holders, coin cells."""
    st = new_scene(path)
    for i, (s, fin) in enumerate(
        (("M6", "stainless_a2"), ("M8", "brass"), ("M10", "black_oxide"), ("M12", "zinc_clear"))
    ):
        t = METRIC[s]
        x = -0.152 + 0.027 * i
        k, P, h = t["k"] * MM, t["P"] * MM, t["washer"][2] * MM
        screw = next(p for p in os.listdir(assets) if p.startswith(f"ISO4017_{s}x"))
        add_ref(st, f"screw_{s}", assets / screw, (x, 0.02, 0), quat_axis_angle((0, 0, 1), 0.4 * i), fin)
        add_ref(st, f"washer_{s}", assets / f"ISO7089_{s}.usda", (x, 0.02, k), (1, 0, 0, 0), fin)
        phi = 0.6 + 0.5 * i
        n = int(np.ceil(h / P)) + 2 + i % 2
        z = k + n * P + P * phi / (2 * np.pi)
        add_ref(st, f"nut_{s}", assets / f"ISO4032_{s}.usdc", (x, 0.02, z), quat_axis_angle((0, 0, 1), phi), fin)
        lfin = FINISHES[(i + 3) % len(FINISHES)]
        add_ref(
            st,
            f"lnut_{s}",
            assets / f"ISO4032_{s}.usdc",
            (x + 0.006, -0.022, 0),
            quat_axis_angle((0, 0, 1), 0.3 + i),
            lfin,
        )
        add_ref(
            st,
            f"lwasher_{s}",
            assets / f"ISO7089_{s}.usda",
            (x - 0.004, -0.048, 0),
            (1, 0, 0, 0),
            FINISHES[(i + 1) % 6],
        )
    up = quat_axis_angle((0, 1, 0), -np.pi / 2)  # cell axis x -> z: standing on its - end
    for i, (n, x) in enumerate((("AA", -0.035), ("18650", -0.011), ("21700", 0.015), ("C", 0.047), ("D", 0.084))):
        c = CELLS[n]
        q = qmul(quat_axis_angle((0, 0, 1), -1.45 + 0.12 * i), up)
        lay(st, f"cell_{n}", assets / f"Cell_{n}.usda", (x, 0.012 - 0.006 * (i % 2), c["L"] / 2 * MM), q)
    lay(st, "cell_AAA", assets / "Cell_AAA.usda", (-0.012, -0.045, 0.00525), quat_axis_angle((0, 0, 1), 0.25))
    holders = {"AA": (0.135, 0.035, 0.2), "CR2032": (0.066, -0.052, -0.2), "9V": (0.128, -0.045, 0.2)}
    for n, (hx, hy, yaw) in holders.items():
        add_ref(st, f"holder_{n}", assets / f"Holder_{n}.usda", (hx, hy, 0), quat_axis_angle((0, 0, 1), yaw))
        place_seated(st, f"holder_{n}", f"seated_{n}", assets / f"Cell_{n}.usda", n, (hx, hy, 0), yaw)
    lay(st, "coin_LR44", assets / "Cell_LR44.usda", (0.022, -0.062, 0.0027), quat_axis_angle((0, 0, 1), 0.4))
    flip = qmul(quat_axis_angle((0, 0, 1), 1.1), quat_axis_angle((1, 0, 0), np.pi))
    lay(st, "coin_CR2032", assets / "Cell_CR2032.usda", (0.036, -0.082, 0.0016), flip)
    return save(st)


def variation_scene(tmp, path, seed=4):
    """Ten drawn instances of an M10 cap screw, nut and washer, eight AA cells, three 9V blocks, and
    at the right the newest parts: NIST task board pegs standing in their holes, a dowel pin in
    its block, and loose dowel pins, all drawn too."""
    from quincaillerie import resolve

    a = generate(
        resolve("cap_screw", "M10", 35, ["nut", "washer"]),
        str(tmp),
        "var_m10",
        count=10,
        seed=seed,
        defect_rate=0.3,
        scene=False,
    )
    c = generate(resolve("cell", "AA"), str(tmp), "var_aa", count=8, seed=2, defect_rate=0.4, scene=False)
    n = generate(resolve("cell", "9V"), str(tmp), "var_9v", count=3, seed=3, defect_rate=0.6, scene=False)
    st = new_scene(path)
    A = Path(a.out_dir) / "assets"
    for i in range(10):
        y = -0.09 + 0.02 * i
        q = qmul(quat_axis_angle((0, 0, 1), 0.08 * (i - 5)), quat_axis_angle((0, 1, 0), np.pi / 2))
        lay(st, f"s{i}", A / f"ISO4762_M10x35_{i:03d}.usdc", (-0.095, y, 0.0085), q)
        lay(st, f"n{i}", A / f"ISO4032_M10_{i:03d}.usdc", (-0.022, y, 0), quat_axis_angle((0, 0, 1), 0.4 * i))
        lay(st, f"w{i}", A / f"ISO7089_M10_{i:03d}.usda", (0.012, y, 0), (1, 0, 0, 0))
    for i in range(8):
        lay(
            st,
            f"c{i}",
            Path(c.out_dir) / "assets" / f"Cell_AA_{i:03d}.usda",
            (0.065, -0.085 + 0.019 * i, 0.00725),
            quat_axis_angle((0, 0, 1), 0.03 * i + (np.pi if i % 2 else 0)),
        )
    for i in range(3):
        lay(
            st,
            f"b{i}",
            Path(n.out_dir) / "assets" / f"Cell_9V_{i:03d}.usda",
            (0.135, -0.06 + 0.045 * i, 0.00875),
            quat_axis_angle((0, 0, 1), np.pi * (i % 2)),
        )
    pg = {
        k: generate(resolve("peg", k, None, ["peg_hole"]), str(tmp), f"var_{k}", count=1, seed=seed, scene=False)
        for k in ("round_12", "rect_16")
    }
    for j, (k, res) in enumerate(pg.items()):
        P = Path(res.out_dir) / "assets"
        shape, d = k.split("_")
        x, y = 0.215, 0.035 + 0.05 * j
        block = P / f"NIST_{shape}_hole_{d}_000.usda"
        add_ref(st, f"h{j}", block, (x, y, 0), (1, 0, 0, 0), "black_oxide")
        add_ref(st, f"p{j}", P / f"NIST_{shape}_peg_{d}_000.usda", (x, y, peg_in_hole(block)))
    pb = generate(resolve("pin", "8", None, ["pin_block"]), str(tmp), "var_pin", count=1, seed=seed, scene=False)
    P = Path(pb.out_dir) / "assets"
    blk, pin = P / "PinBlock_8F8_000.usda", P / "ISO8734_8x24_000.usda"
    add_ref(st, "pb", blk, (0.215, -0.015, 0), (1, 0, 0, 0), "black_oxide")
    add_ref(st, "pp", pin, (0.215, -0.015, pin_in_hole(pin, blk)))
    pins = generate(resolve("pin", "8"), str(tmp), "var_pins", count=6, seed=seed + 1, scene=False)
    for i in range(6):
        lay(
            st,
            f"d{i}",
            Path(pins.out_dir) / "assets" / f"ISO8734_8x24_{i:03d}.usda",
            (0.215, -0.095 + 0.0115 * i, 0.004),
            qmul(quat_axis_angle((0, 0, 1), 0.05 * (i - 3)), quat_axis_angle((0, 1, 0), np.pi / 2)),
        )
    return save(st)


# ------------------------------------------------------------------ the variation slides (README carousel)
RUSTING = ("zinc_clear", "zinc_yellow", "black_oxide", "steel_plain")  # stainless and brass never rust
WEAR_STATES = {  # what the sampler's wear states draw, at a level that shows
    "new": dict(scratches=0.08),
    "used": dict(scratches=0.6, dirt=0.2),
    "oily": dict(scratches=0.4, oil=0.9),
    "dirty": dict(scratches=0.4, dirt=0.8),
    "rusty": dict(scratches=0.5, rust=0.8),
}


def _variant_set(tmp, name):
    """An empty set with the material library, where parts are written with chosen variations."""
    from quincaillerie import resolve

    res = generate(resolve("washer", "M3"), str(tmp), name, scene=False, vary=())
    return Path(res.out_dir) / "assets"


def _write(assets, part, finish, v, name):
    from quincaillerie.generator import write_part

    # simple colliders: the parts are only dropped to rest, and the envelope settles them fast
    return assets / Path(write_part(part, str(assets), finish, v, name, collider="simple")["file"]).name


def rust_scene(tmp, path):
    """M12 nuts in the four finishes that rust (rows), rust 0, 0.3, 0.6 and 0.9 (columns)."""
    from quincaillerie.generator import Part
    from quincaillerie.variation import FastenerVariation

    assets = _variant_set(tmp, "rust")
    st = new_scene(path)
    for i, fin in enumerate(RUSTING):
        for j, rust in enumerate((0.0, 0.3, 0.6, 0.9)):
            v = FastenerVariation(rust=rust, scratches=0.3, seed=100 + 4 * i + j)
            f = _write(assets, Part("nut", "M12"), fin, v, f"nut_{fin}_{j}")
            lay(st, f"n_{i}_{j}", f, (-0.045 + 0.03 * j, 0.045 - 0.03 * i, 0), quat_axis_angle((0, 0, 1), 0.3 * j))
    return save(st)


def wear_scene(tmp, path):
    """One M10 cap screw and nut per wear state (columns): zinc plated in front, stainless behind,
    which gets the same draws but never rusts."""
    from quincaillerie.generator import Part
    from quincaillerie.variation import FastenerVariation

    assets = _variant_set(tmp, "wear")
    st = new_scene(path)
    side = quat_axis_angle((0, 1, 0), np.pi / 2)  # lying, its axis along x
    for i, fin in enumerate(("stainless_a2", "zinc_clear")):
        for j, (state, w) in enumerate(WEAR_STATES.items()):
            w = dict(w, rust=0.0) if fin == "stainless_a2" else w
            v = FastenerVariation(seed=200 + 10 * i + j, **w)
            screw = _write(assets, Part("cap_screw", "M10", 30.0, "12.9"), fin, v, f"s_{fin}_{state}")
            nut = _write(assets, Part("nut", "M10"), fin, v, f"n_{fin}_{state}")
            x, y = -0.125 + 0.052 * j, 0.03 - 0.06 * i
            lay(st, f"s_{i}_{j}", screw, (x, y, 0.008), qmul(quat_axis_angle((0, 0, 1), 0.15), side))
            lay(st, f"n_{i}_{j}", nut, (x + 0.012, y - 0.022, 0), quat_axis_angle((0, 0, 1), 0.4 * j))
    save(st)
    settle(path)  # dropped in MuJoCo: each screw rests on its head and its thread
    return str(path)


def labels_scene(tmp, path):
    """AA cells standing, label wear and dirt from none to the most the sampler draws."""
    from quincaillerie.generator import Part
    from quincaillerie.variation import CellVariation

    assets = _variant_set(tmp, "labels")
    st = new_scene(path)
    up = quat_axis_angle((0, 1, 0), -np.pi / 2)
    for j, wear in enumerate(np.linspace(0.0, 1.0, 6)):
        v = CellVariation(label_wear=float(wear), dirt=float(0.5 * wear), seed=300 + j)
        f = _write(assets, Part("cell", "AA"), None, v, f"cell_{j}")
        q = qmul(quat_axis_angle((0, 0, 1), -1.4 + 0.05 * j), up)
        lay(st, f"cell_{j}", f, origin_for((-0.05 + 0.02 * j, 0.0, 0.025), q, 0.00725), q)
    return save(st)


def blender(scene, out, size, cam, lens, fstop, samples):
    subprocess.run(
        [sys.executable, str(HERE / "render_blender.py"), str(scene), str(out), *map(str, size), str(samples)]
        + [str(v) for v in cam]
        + [str(lens), str(fstop)],
        check=True,
        stdout=subprocess.DEVNULL,
    )


def social(hero_png: Path, logo_png: Path, out: Path):
    from PIL import Image, ImageDraw, ImageFont

    W, H, band_h = 1280, 640, 190
    img = Image.open(hero_png).convert("RGB")
    top_h = H - band_h  # the render fills the top, the band holds logo and tagline below it
    s = max(W / img.width, top_h / img.height)
    img = img.resize((int(img.width * s), int(img.height * s)), Image.LANCZOS)
    left, top = (img.width - W) // 2, (img.height - top_h) // 2
    canvas = Image.new("RGB", (W, H), (255, 255, 255))
    canvas.paste(img.crop((left, top, left + W, top + top_h)), (0, 0))
    logo = Image.open(logo_png).convert("RGBA")
    k = 92 / logo.height
    logo = logo.resize((int(logo.width * k), 92), Image.LANCZOS)
    canvas.paste(logo, (56, H - 172), logo)
    d = ImageDraw.Draw(canvas)
    try:
        import matplotlib

        font = ImageFont.truetype(os.path.join(matplotlib.get_data_path(), "fonts", "ttf", "DejaVuSans.ttf"), 30)
    except (ImportError, OSError):
        font = ImageFont.load_default()
    tagline = "Standard hardware assets generator for Physical AI · OpenUSD · MuJoCo"
    d.text((62, H - 66), tagline, fill=(22, 25, 29), font=font)
    canvas.save(out)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--samples", type=int, default=128)
    ap.add_argument("--out", default="docs/images")
    ap.add_argument("--only", default="logo,fasteners,dowels,pegs,cells,variation,social")
    args = ap.parse_args(argv)
    out = Path(args.out)
    only = args.only.split(",")
    if "logo" in only:
        subprocess.run([sys.executable, str(HERE / "make_logo.py"), str(out)], check=True)
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        generate(catalog_parts(), str(tmp), "catalog", scene=False, vary=())
        assets = tmp / "catalog" / "assets"
        if "fasteners" in only:
            sc = fasteners_scene(assets, tmp / "catalog" / "fasteners.usda")
            blender(
                sc,
                out / "fasteners.jpg.png",
                (1600, 900),
                (0.0, -0.38, 0.20, 0.0, -0.035, 0.008),  # focus between the front parts and the row
                47,
                16,  # a small aperture: the parts in front stay sharp
                args.samples,
            )
        if "dowels" in only:
            sc = dowels_scene(assets, tmp / "catalog" / "dowels.usda")
            blender(
                sc, out / "dowels.jpg.png", (1600, 900), (0.01, -0.32, 0.19, 0.01, 0.004, 0.012), 44, 0, args.samples
            )
        if "pegs" in only:
            sc = pegs_scene(assets, tmp / "catalog" / "pegs.usda")
            blender(sc, out / "pegs.jpg.png", (1600, 900), (0.0, -0.26, 0.30, 0.0, 0.045, 0.0), 41, 16, args.samples)
        if "cells" in only:
            sc = cells_scene(assets, tmp / "catalog" / "cells.usda")
            blender(
                sc, out / "cells.jpg.png", (1600, 900), (0.02, -0.36, 0.24, 0.015, -0.025, 0.012), 45, 0, args.samples
            )
        if "variation" in only:
            sc = variation_scene(tmp, tmp / "variation.usda")
            os.environ["EXPOSURE"] = "-1.5"
            blender(
                sc,
                out / "variation.jpg.png",
                (1600, 900),
                (0.072, -0.36, 0.29, 0.072, -0.004, 0.0),
                40,
                0,
                args.samples,
            )
            os.environ.pop("EXPOSURE")
        if "social" in only:
            sc = showcase_scene(assets, tmp / "catalog" / "showcase.usda")
            blender(
                sc, out / "showcase.png", (2560, 900), (0.012, -0.40, 0.17, 0.012, -0.008, 0.016), 38, 8, args.samples
            )
            social(out / "showcase.png", out / "logo.png", out / "social_preview.png")
            (out / "showcase.png").unlink()
        slides = {  # the variation carousel: scene, camera (eye, target), lens
            "rust": (rust_scene, (0.0, -0.17, 0.20, 0.0, 0.0, 0.0), 42),
            "wear": (wear_scene, (0.005, -0.30, 0.20, 0.005, -0.012, 0.0), 44),
            "labels": (labels_scene, (0.0, -0.20, 0.07, 0.0, 0.0, 0.025), 50),
        }
        for name, (build, cam, lens) in slides.items():
            if name in only:
                (out / "variants").mkdir(exist_ok=True)
                sc = build(tmp / name, tmp / f"{name}.usda")
                blender(sc, out / "variants" / f"{name}.jpg.png", (1600, 900), cam, lens, 0, args.samples)
        from PIL import Image

        for png in (out / "variants").glob("*.jpg.png") if (out / "variants").exists() else ():
            Image.open(png).convert("RGB").save(png.with_suffix(""), quality=90)
            png.unlink()
        for name in ("fasteners", "dowels", "pegs", "cells", "variation"):
            png = out / f"{name}.jpg.png"
            if png.exists():
                Image.open(png).convert("RGB").save(out / f"{name}.jpg", quality=90)
                png.unlink()


if __name__ == "__main__":
    main()
