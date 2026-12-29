"""The pegs and holes of the NIST Assembly Task Board 1, as OpenUSD assets.

The sizes are those NVIDIA's Factory and IndustReal simulate (their asset tables): round pegs of
4, 8, 12 and 16 mm and rectangular pegs of 4 x 4, 8 x 7, 12 x 8 and 16 x 10 mm, 50 mm long, each
with its hole. The pegs are stock parts: a round peg is a ground g6 rod chamfered C0.5 at both ends,
a rectangular peg parallel key steel (width in h9, thickness in h11), its long edges chamfered, its
ends square. Both vary within those classes (``variation.py``). A hole has one size, Factory's, and
is blind: 23 mm deep in a 40 x 40 x 28 mm steel block, as IndustReal's insert. Clearance is 0.05 to
0.26 mm per side, so every peg goes in.

Collision: a peg is one convex hull of its true shape; a block is convex pieces whose inner faces
lie on the hole's outline (sectors tangent to a round hole, four slabs around a rectangular one) and
a floor under the hole, so the hole is never narrower than drawn.
"""

from __future__ import annotations

import numpy as np

from .catalog import (
    PEG_HOLE_DEPTH,
    PEG_HOLE_HEIGHT,
    PEG_HOLE_SIDE,
    PEG_LENGTH,
    RECT_PEGS,
    ROUND_PEG_CHAMFER,
    peg_hole_mm,
    peg_hole_name,
    peg_key,
    peg_name,
    round_peg_limits_mm,
)
from .fasteners import DETAIL, MM, _looks, _save
from .materials import FINISHES
from .threads import mesh_mass_props
from .usd import (
    VisualBuilder,
    collider_hull,
    inertia_principal,
    mate_frame,
    new_stage,
    physics_material,
    revolve_profile,
    rigid_body,
    set_attrs,
    uv_box,
    uv_cylindrical,
)
from .variation import PegHoleVariation, PegVariation, as_attrs, tolerance_range

PEG_HULL_SIDES = 256  # a round peg's collision hull: inside the true circle by at most 0.008 % of its radius
# m: distance from which contacts are generated. From 0.05 mm, a rectangular peg turned by 10 degrees slips
# into its hole when it falls on the rim (PhysX, 1/120 s); from 0.1 mm it stays out
CONTACT_OFFSET = 0.0001
HOLE_SECTORS = 24  # convex pieces around a round hole (a multiple of 8: the square's corners are on them)
STANDARD = "NIST ATB1, Factory sizes"


def _status(key, v):
    """'middle of its classes' for a peg whose every size is at the middle of its class."""
    cols = ("diameter_dmm", "width_dmm", "thickness_dmm", "edge_chamfer_mm")
    for col in cols:
        x = getattr(v, col)
        if x is not None:
            lo, hi = tolerance_range("peg", col, key, PEG_LENGTH)
            if abs(x - (lo + hi) / 2) > 1e-9:
                return "varied within tolerance"
    lo, hi = tolerance_range("peg", "length_dmm", key, PEG_LENGTH)
    middle = 0.0 if v.shape == "round" else (lo + hi) / 2
    return "varied within tolerance" if abs(v.length_dmm - middle) > 1e-9 else "middle of its classes"


def round_peg_profile(d, length, c):
    """(r, z) outline of a round peg along +z, chamfered by c at 45 degrees at both ends."""
    r = d / 2
    return np.array([(0.0, 0.0), (r - c, 0.0), (r, c), (r, length - c), (r - c, length), (0.0, length)])


def rect_section(b, h, c):
    """The octagon of a rectangular peg (width b along x, thickness h along y), its corners
    chamfered by c: [(x, y)] counter-clockwise."""
    a, e = b / 2, h / 2
    return np.array(
        [(a, -e + c), (a, e - c), (a - c, e), (-a + c, e), (-a, e - c), (-a, -e + c), (-a + c, -e), (a - c, -e)]
    )


def prism(section, length):
    """A straight prism of a convex section along z, from 0 to length: V, F (outward)."""
    n = len(section)
    V = np.vstack([np.c_[section, np.zeros(n)], np.c_[section, np.full(n, length)], [[0, 0, 0], [0, 0, length]]])
    F = []
    for i in range(n):
        j = (i + 1) % n
        F += [[i, j, n + j], [i, n + j, n + i]]  # sides
        F += [[2 * n, j, i], [2 * n + 1, n + i, n + j]]  # bottom (facing -z), top (facing +z)
    return V, np.array(F)


def peg_dimensions(key, v=None):
    """The drawn sizes of a peg (m): its diameter, or width and thickness, its length and chamfer."""
    shape, d = peg_key(key)
    v = v or PegVariation(shape=shape)
    L = (PEG_LENGTH + v.length_dmm) * MM
    if shape == "round":
        dia = d + (v.diameter_dmm if v.diameter_dmm is not None else sum(round_peg_limits_mm(d)) / 2 - d)
        return dict(diameter=dia * MM, length=L, chamfer=ROUND_PEG_CHAMFER * MM)
    p = RECT_PEGS[d]
    width = p["b"] + (v.width_dmm if v.width_dmm is not None else -p["b_tol"] / 2)
    thick = p["h"] + (v.thickness_dmm if v.thickness_dmm is not None else -p["h_tol"] / 2)
    c = v.edge_chamfer_mm if v.edge_chamfer_mm is not None else sum(p["c"]) / 2
    return dict(width=width * MM, thickness=thick * MM, length=L, chamfer=c * MM)


def write_peg(path, key="round_8", finish="steel_plain", v=None, name=None, detail="normal"):
    """A peg of the NIST task board, standing on its end along +Z."""
    shape, d = peg_key(key)
    v = v or PegVariation(shape=shape)
    dims = peg_dimensions(key, v)
    name = name or peg_name(key)
    R = f"/{name}"
    stage, root = new_stage(path, name)
    steel = physics_material(stage, R, "steel", v.friction)
    L, c = dims["length"], dims["chamfer"]
    if shape == "round":
        prof = round_peg_profile(dims["diameter"], L, c)
        V, F = revolve_profile(prof, DETAIL[detail][0])
        uv = uv_cylindrical(V, F, "z", vscale=100.0)
        th = np.linspace(0, 2 * np.pi, PEG_HULL_SIDES, endpoint=False)
        hull = [[r * np.cos(t), r * np.sin(t), z] for r, z in prof if r > 0 for t in th] + [[0, 0, 0], [0, 0, L]]
        sizes = dict(diameter=dims["diameter"], toleranceClass="g6")
        designation = f"round peg {d} mm, g6 rod"
    else:
        sec = rect_section(dims["width"], dims["thickness"], c)
        V, F = prism(sec, L)
        uv = uv_box(V, F, 100.0)
        hull = V
        sizes = dict(width=dims["width"], thickness=dims["thickness"], toleranceClass="h9 x h11")
        designation = f"rectangular peg {RECT_PEGS[d]['b']} x {RECT_PEGS[d]['h']} mm, key steel"
    vb = VisualBuilder()
    vb.add(V, F, "finish", uv)
    _, subsets = vb.write(stage, f"{R}/Visual/{name}_mesh", R, variant_mats=("finish",))
    _looks(stage, root, name, subsets, finish, v, path)
    _, m, com, inertia = mesh_mass_props(V, F, v.density)
    ev, q = inertia_principal(inertia)
    rigid_body(root, m, com, ev, q)
    collider_hull(stage, f"{R}/Collision/hull", hull, pmat=steel)
    set_attrs(
        root,
        dict(
            category="peg",
            collision="hull",
            standard=STANDARD,
            designation=designation,
            shape=shape,
            size=str(d),
            length=L,
            chamfer=c,
            finishes=FINISHES,
            dimensionsStatus=_status(key, v),
            mass=m,
            compatibleWith=[peg_hole_name(key)],
            **sizes,
            **as_attrs(v),
        ),
    )
    # where the peg enters its hole: its lower end, on the axis
    mate_frame(stage, f"{R}/MateFrame_tip", (0, 0, 0), (1, 0, 0, 0), dict(role="peg", shape=shape, axis="+Z"))
    _save(stage, "peg", CONTACT_OFFSET)
    return dict(name=name, kind="peg", size=f"{shape}_{d}", mass_g=m * 1e3, colliders=1, **as_attrs(v))


def _square(a, half):
    """Point of the square of half side `half` seen from its centre at angle a."""
    return half / max(abs(np.cos(a)), abs(np.sin(a))) * np.array([np.cos(a), np.sin(a)])


def _rectangle(a, hx, hy):
    """Point of the rectangle of half sizes hx, hy seen from its centre at angle a."""
    c, s = abs(np.cos(a)), abs(np.sin(a))
    k = min(hx / c if c > 1e-12 else np.inf, hy / s if s > 1e-12 else np.inf)
    return k * np.array([np.cos(a), np.sin(a)])


def hole_outline(shape, w, t, n=96):
    """Angles and points (x, y) of a hole's outline: a circle of diameter w sampled at n angles (a
    multiple of 8), or a w x t rectangle; every corner of the hole and of the block's square at one
    of the angles."""
    if shape == "round":
        n = int(np.ceil(n / 8) * 8)
        th = np.arange(n) * 2 * np.pi / n
        return th, w / 2 * np.c_[np.cos(th), np.sin(th)]
    a = np.arctan2(t, w)
    th = np.unique(np.mod(np.r_[np.arange(8) * np.pi / 4, a, np.pi - a, np.pi + a, -a], 2 * np.pi).round(12))
    return th, np.array([_rectangle(x, w / 2, t / 2) for x in th])


def block_mesh(shape, side, height, depth, w, t, n=96):
    """A square block with a blind hole along z, its entry on top (z = height) and its floor at
    height - depth: V, F (outward)."""
    th, hole = hole_outline(shape, w, t, n)
    n = len(th)
    floor = height - depth
    sq = np.array([_square(a, side / 2) for a in th])
    V = np.vstack(
        [
            np.c_[hole, np.full(n, floor)],  # 0: hole, at its floor
            np.c_[hole, np.full(n, height)],  # n: hole, at its entry
            np.c_[sq, np.zeros(n)],  # 2n: outside, bottom
            np.c_[sq, np.full(n, height)],  # 3n: outside, top
            [[0, 0, floor], [0, 0, 0]],  # 4n: the hole's floor and the bottom, at the centre
        ]
    )
    F = []
    hf, he, ob, ot, cf, cb = 0, n, 2 * n, 3 * n, 4 * n, 4 * n + 1
    for i in range(n):
        j = (i + 1) % n
        F += [[he + i, ot + i, ot + j], [he + i, ot + j, he + j]]  # top, facing +z
        F += [[cb, ob + j, ob + i]]  # bottom, facing -z
        F += [[ob + i, ob + j, ot + j], [ob + i, ot + j, ot + i]]  # outside walls
        F += [[hf + i, he + i, he + j], [hf + i, he + j, hf + j]]  # hole wall, facing the axis
        F += [[cf, hf + i, hf + j]]  # the hole's floor, facing up
    return V, np.array(F)


def block_pieces(shape, side, height, depth, w, t, sectors=HOLE_SECTORS):
    """The block as convex pieces: a floor under the hole, and around it sectors (a round hole,
    each inner face a chord tangent to the circle) or four slabs (a rectangular hole)."""
    floor, s = height - depth, side / 2
    pieces = [np.array([[x, y, z] for x in (-s, s) for y in (-s, s) for z in (0.0, floor)])]
    if shape == "round":
        dth = 2 * np.pi / sectors
        k = 1 / np.cos(dth / 2)  # from a chord's middle out to its ends
        for i in range(sectors):
            pts = []
            for a in (i * dth, (i + 1) * dth):
                x, y = w / 2 * k * np.array([np.cos(a), np.sin(a)])
                X, Y = _square(a, s)
                pts += [[x, y, floor], [x, y, height], [X, Y, floor], [X, Y, height]]
            pieces.append(np.array(pts))
        return pieces
    hx, hy = w / 2, t / 2

    def box(x0, x1, y0, y1):
        return np.array([[x, y, z] for x in (x0, x1) for y in (y0, y1) for z in (floor, height)])

    return pieces + [box(hx, s, -s, s), box(-s, -hx, -s, s), box(-hx, hx, hy, s), box(-hx, hx, -s, -hy)]


def write_peg_hole(path, key="round_8", finish="steel_plain", v=None, name=None, detail="normal"):
    """The block of a NIST peg: a steel square with the peg's blind hole along +Z."""
    shape, d = peg_key(key)
    v = v or PegHoleVariation()
    w, t = (x * MM for x in peg_hole_mm(key))
    side, H, D = PEG_HOLE_SIDE * MM, PEG_HOLE_HEIGHT * MM, PEG_HOLE_DEPTH * MM
    name = name or peg_hole_name(key)
    R = f"/{name}"
    stage, root = new_stage(path, name)
    steel = physics_material(stage, R, "steel", v.friction)
    V, F = block_mesh(shape, side, H, D, w, t, DETAIL[detail][0] + 24)
    vb = VisualBuilder()
    vb.add(V, F, "finish", uv_box(V, F, 30.0))  # a texture tile of about 3 cm
    _, subsets = vb.write(stage, f"{R}/Visual/{name}_mesh", R, variant_mats=("finish",))
    _looks(stage, root, name, subsets, finish, v, path)
    _, m, com, inertia = mesh_mass_props(V, F, v.density)
    ev, q = inertia_principal(inertia)
    rigid_body(root, m, com, ev, q)
    pieces = block_pieces(shape, side, H, D, w, t)
    for i, pts in enumerate(pieces):
        collider_hull(stage, f"{R}/Collision/piece_{i:02d}", pts, pmat=steel)
    sizes = dict(holeDiameter=w) if shape == "round" else dict(holeWidth=w, holeThickness=t)
    set_attrs(
        root,
        dict(
            category="peg_hole",
            collision="pieces",
            standard=STANDARD,
            designation=f"block, {shape} hole {d}, {PEG_HOLE_DEPTH:g} mm deep",
            shape=shape,
            size=str(d),
            holeDepth=D,
            side=side,
            height=H,
            finishes=FINISHES,
            dimensionsStatus="nominal",
            mass=m,
            compatibleWith=[peg_name(key)],
            **sizes,
            **as_attrs(v),
        ),
    )
    # the hole's entry, on top, where a peg goes in (downwards, along -Z)
    mate_frame(stage, f"{R}/MateFrame_hole", (0, 0, H), (1, 0, 0, 0), dict(role="bore", shape=shape, axis="-Z"))
    _save(stage, "peg_hole", CONTACT_OFFSET)
    return dict(name=name, kind="peg_hole", size=f"{shape}_{d}", mass_g=m * 1e3, colliders=len(pieces), **as_attrs(v))
