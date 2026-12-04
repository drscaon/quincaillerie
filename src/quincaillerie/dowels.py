"""Dowel pins (ISO 8734) and the block they go into, as OpenUSD assets.

A pin is a hardened steel cylinder ground to m6, chamfered at its leading end and crowned at the
other. A block is a steel square with one reamed through hole, in a hole class (H7, G7 or F8,
ISO 286). Both vary within their tolerances (``variation.py``): the pin's diameter across m6 and
its length across its tolerance, the hole's diameter across its class. Their difference, a few
micrometres either way, decides whether the pin goes in by hand or needs a press, and the
collision pieces keep it: the pin's collision is one convex hull of its true size, the hole's a
ring of convex sectors whose inner faces touch the hole's true circle, so the hole is never
narrower than drawn. A rigid-body engine cannot press a pin in: a pin with interference stops on
its chamfer (docs/physics.md).
"""

from __future__ import annotations

import numpy as np

from .catalog import (
    BLOCK_SIDE,
    BLOCK_THICKNESS,
    DEFAULT_HOLE_CLASS,
    DEFAULT_PIN_LENGTH,
    PIN_CHAMFER_DEG,
    PINS,
    hole_limits_mm,
    pin_block_name,
    pin_key,
    pin_limits_mm,
    pin_name,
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
from .variation import BlockVariation, PinVariation, as_attrs

PIN_HULL_SIDES = 256  # the pin's collision hull: inside the true circle by at most 0.008 % of its radius
# contacts from 1 µm on: a pin and its hole are micrometres apart (Blender takes a tenth of it as its
# collision margin, which a larger offset would make wider than the fit)
CONTACT_OFFSET = 1e-6
HOLE_SECTORS = 24  # convex pieces around a block's hole (a multiple of 8: the square's corners are on them)


def _status(change, limits, d, length_change, fit):
    """'nominal' for a part at the middle of its class (a pin is never made to its nominal size)."""
    middle = (limits[0] + limits[1]) / 2 - d
    return "varied within tolerance" if abs(change - middle) > 1e-9 or length_change else f"nominal, middle of {fit}"


def crown_radius(d: float) -> float:
    """Radius of the crowned end (DIN 6325: about d)."""
    return d


def pin_profile(d, length, c, crown=None, n_crown=12):
    """(r, z) outline of a pin standing on its chamfered end, z from 0 to length (mm or m alike).

    The crowned end is a sphere of radius about d (crown_radius) over an axial length `crown` (DIN
    6325, about d / 10; None: the whole sphere, from the edge). The sphere alone would reach the
    cylinder only 0.13 d below the end, so a straight line tangent to it joins it to the cylinder
    at `crown` from the end, the convex outline through both."""
    r = d / 2
    cr = c * np.tan(np.radians(PIN_CHAMFER_DEG))  # how deep the chamfer cuts, on the radius
    R = crown_radius(d)
    prof = [(0.0, 0.0), (r - cr, 0.0), (r, c)]
    centre = np.array([0.0, length - R])  # (r, z) of the sphere's centre, on the axis
    if crown is None:
        start = np.arcsin(r / R)
        prof.append((r, length - R + R * np.cos(start)))
    else:
        P = np.array([r, length - crown])  # where the crown meets the cylinder
        v = P - centre
        dist = np.linalg.norm(v)
        # the tangent point T on the sphere, seen from P: angle from the axis to T
        start = np.arctan2(v[0], v[1]) - np.arccos(R / dist)
        prof.append(tuple(P))
    for a in np.linspace(start, 0.0, n_crown + 1)[(0 if crown is not None else 1) :]:
        prof.append((R * np.sin(a), length - R + R * np.cos(a)))
    return np.asarray(prof)


def pin_dimensions(d, length=None, v=None):
    """The drawn diameter, length and chamfer of a pin (m)."""
    d = pin_key(d)
    v = v or PinVariation()
    length = length or DEFAULT_PIN_LENGTH[d]
    return (d + v.diameter_dmm) * MM, (length + v.length_dmm) * MM, PINS[d]["c"] * MM


def write_pin(path, d=6, length=None, finish="steel_plain", v=None, name=None, detail="normal"):
    """ISO 8734 dowel pin, standing on its chamfered end along +Z."""
    d = pin_key(d)
    length = float(length or DEFAULT_PIN_LENGTH[d])
    v = v or PinVariation()
    dia, L, c = pin_dimensions(d, length, v)
    name = name or pin_name(d, length)
    R = f"/{name}"
    stage, root = new_stage(path, name)
    steel = physics_material(stage, R, "steel", v.friction)
    prof = pin_profile(dia, L, c, PINS[d]["crown"] * MM)
    V, F = revolve_profile(prof, DETAIL[detail][0])
    vb = VisualBuilder()
    vb.add(V, F, "finish", uv_cylindrical(V, F, "z", vscale=100.0))
    _, subsets = vb.write(stage, f"{R}/Visual/{name}_mesh", R, variant_mats=("finish",))
    _looks(stage, root, name, subsets, finish, v, path)
    _, m, com, inertia = mesh_mass_props(V, F, v.density)
    ev, q = inertia_principal(inertia)
    rigid_body(root, m, com, ev, q)
    th = np.linspace(0, 2 * np.pi, PIN_HULL_SIDES, endpoint=False)
    hull = [[r * np.cos(t), r * np.sin(t), z] for r, z in prof if r > 0 for t in th] + [[0, 0, 0], [0, 0, L]]
    collider_hull(stage, f"{R}/Collision/hull", hull, pmat=steel)
    set_attrs(
        root,
        dict(
            category="pin",
            collision="hull",
            standard="ISO 8734",
            designation=f"ISO 8734 - {d} x {length:g} - A - St",
            size=str(d),
            diameter=dia,
            length=L,
            chamfer=c,
            toleranceClass="m6",
            finishes=FINISHES,
            dimensionsStatus=_status(v.diameter_dmm, pin_limits_mm(d), d, v.length_dmm, "m6"),
            mass=m,
            compatibleWith=[pin_block_name(d, k) for k in ("H7", "G7", "F8")],
            **as_attrs(v),
        ),
    )
    # where the pin enters a hole: its chamfered end, on the axis
    mate_frame(stage, f"{R}/MateFrame_tip", (0, 0, 0), (1, 0, 0, 0), dict(role="pin", diameter=dia, axis="+Z"))
    _save(stage, "pin", CONTACT_OFFSET)
    return dict(name=name, kind="pin", size=str(d), length_mm=length, mass_g=m * 1e3, colliders=1, **as_attrs(v))


def block_dimensions(d, v=None):
    """The side, thickness and drawn hole diameter of a pin's block (m)."""
    d = pin_key(d)
    v = v or BlockVariation()
    return BLOCK_SIDE * d * MM, BLOCK_THICKNESS * d * MM, (d + v.hole_dmm) * MM


def _square(a, half):
    """Point of the square of half side `half` seen from its centre at angle a."""
    return half / max(abs(np.cos(a)), abs(np.sin(a))) * np.array([np.cos(a), np.sin(a)])


def block_mesh(side, thickness, hole_d, n=96, chamfer=0.0):
    """A square block with a through hole along z, from z = 0 to its thickness, the hole's entry
    (on top) chamfered at 45 degrees by `chamfer`: V, F (outward)."""
    n = int(np.ceil(n / 8) * 8)  # the square's corners at multiples of 45 degrees
    th = np.arange(n) * 2 * np.pi / n
    r = hole_d / 2
    circle = np.c_[np.cos(th), np.sin(th)]
    sq = np.array([_square(a, side / 2) for a in th])
    V = np.vstack(
        [
            np.c_[r * circle, np.zeros(n)],  # 0: hole, bottom
            np.c_[r * circle, np.full(n, thickness - chamfer)],  # n: hole, where the chamfer starts
            np.c_[sq, np.zeros(n)],  # 2n: outside, bottom
            np.c_[sq, np.full(n, thickness)],  # 3n: outside, top
            np.c_[(r + chamfer) * circle, np.full(n, thickness)],  # 4n: the chamfer's edge, on top
        ]
    )
    F = []
    for i in range(n):
        j = (i + 1) % n
        hb, hc, ob, ot, ht = 0, n, 2 * n, 3 * n, 4 * n
        F += [[ht + i, ot + i, ot + j], [ht + i, ot + j, ht + j]]  # top, facing +z
        F += [[hb + i, hb + j, ob + j], [hb + i, ob + j, ob + i]]  # bottom, facing -z
        F += [[ob + i, ob + j, ot + j], [ob + i, ot + j, ot + i]]  # outside walls
        F += [[hb + i, hc + i, hc + j], [hb + i, hc + j, hb + j]]  # hole wall, facing the axis
        F += [[hc + i, ht + i, ht + j], [hc + i, ht + j, hc + j]]  # the chamfer, facing up and in
    return V, np.array(F)


def hole_sectors(side, thickness, hole_d, sectors=HOLE_SECTORS, chamfer=0.0):
    """The block as `sectors` convex pieces around its hole: [points]. Each piece's inner face is
    one chord tangent to the hole's circle, so the hole is never narrower than hole_d; on top, a
    second face follows the 45 degree entry chamfer (the piece stays convex: the chamfer only cuts
    off its inner top edge)."""
    dth = 2 * np.pi / sectors
    k = 1 / np.cos(dth / 2)  # from a chord's middle out to its ends
    out = []
    for i in range(sectors):
        pts = []
        for a in (i * dth, (i + 1) * dth):
            u = np.array([np.cos(a), np.sin(a)])
            x, y = hole_d / 2 * k * u
            pts += [[x, y, 0.0], [x, y, thickness - chamfer]]
            x, y = (hole_d / 2 + chamfer) * k * u
            pts += [[x, y, thickness]]
            x, y = _square(a, side / 2)
            pts += [[x, y, 0.0], [x, y, thickness]]
        out.append(np.array(pts))
    return out


def write_pin_block(path, d=6, hole_class=DEFAULT_HOLE_CLASS, finish="steel_plain", v=None, name=None, detail="normal"):
    """The block of a pin: a steel square, its reamed through hole along +Z."""
    d = pin_key(d)
    v = v or BlockVariation(hole_class=hole_class)
    hole_class = v.hole_class or hole_class
    side, T, hole = block_dimensions(d, v)
    name = name or pin_block_name(d, hole_class)
    R = f"/{name}"
    stage, root = new_stage(path, name)
    steel = physics_material(stage, R, "steel", v.friction)
    ch = v.hole_chamfer_mm * MM
    V, F = block_mesh(side, T, hole, DETAIL[detail][0] + 24, ch)
    vb = VisualBuilder()
    vb.add(V, F, "finish", uv_box(V, F, 30.0))  # a texture tile of about 3 cm
    _, subsets = vb.write(stage, f"{R}/Visual/{name}_mesh", R, variant_mats=("finish",))
    _looks(stage, root, name, subsets, finish, v, path)
    _, m, com, inertia = mesh_mass_props(V, F, v.density)
    ev, q = inertia_principal(inertia)
    rigid_body(root, m, com, ev, q)
    pieces = hole_sectors(side, T, hole, chamfer=ch)
    for i, pts in enumerate(pieces):
        collider_hull(stage, f"{R}/Collision/sector_{i:02d}", pts, pmat=steel)
    set_attrs(
        root,
        dict(
            category="pin_block",
            collision="sectors",
            standard="ISO 286",
            designation=f"block, hole {d} {hole_class}",
            size=str(d),
            holeClass=hole_class,
            holeDiameter=hole,
            holeChamfer=ch,
            side=side,
            thickness=T,
            finishes=FINISHES,
            dimensionsStatus=_status(v.hole_dmm, hole_limits_mm(d, hole_class), d, 0.0, hole_class),
            mass=m,
            compatibleWith=[f"ISO8734_{d}"],
            **as_attrs(v),
        ),
    )
    # the hole's entry, on top, where a pin goes in (downwards, along -Z)
    mate_frame(stage, f"{R}/MateFrame_hole", (0, 0, T), (1, 0, 0, 0), dict(role="bore", diameter=hole, axis="-Z"))
    _save(stage, "pin_block", CONTACT_OFFSET)
    return dict(name=name, kind="pin_block", size=str(d), mass_g=m * 1e3, colliders=len(pieces), **as_attrs(v))
