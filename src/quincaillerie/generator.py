"""Generate assets, their related elements and a scene laying them out on a floor.

One call writes, under ``<out>/<set name>/``:

* ``assets/``     ``count`` distinct instances of every part, each with its own tolerances, defects,
  wear and physics (``variation.py``), or one nominal file per part with ``vary=()``;
* ``materials/``  the shared material library (USD + MaterialX), its textures, and the baked
  textures of the worn instances (``instances/``);
* ``scene.usda``  every instance at rest on a floor collider, plus the assemblies (a nut threaded on
  its screw over a washer, a cell seated in its holder);
* ``instances.csv``   one row per instance with every drawn and measured value, read back from
  the files: the ground truth; ``manifest.json``.
"""

from __future__ import annotations

import os
from dataclasses import dataclass, field

import numpy as np

from .batteries import write_cell, write_holder
from .catalog import (
    BOLT,
    CAP_SCREW,
    CELLS,
    DEFAULT_BOLT_LENGTH,
    DEFAULT_HOLE_CLASS,
    DEFAULT_LENGTH,
    DEFAULT_PIN_LENGTH,
    DEFAULT_PROPERTY_CLASS,
    DOWELS,
    FASTENERS,
    HOLE_CLASSES,
    KINDS,
    METRIC,
    PEG_SHAPES,
    PEG_SIZES,
    PEGS,
    PIN_DIAMETERS,
    PIN_LENGTHS,
    PINS,
    PROPERTY_CLASSES,
    RELATED,
    SIZES,
    THREADED,
    asset_name,
    peg_key,
    pin_key,
)
from .contract import ENGINES
from .dowels import write_pin, write_pin_block
from .fasteners import write_bolt, write_cap_screw, write_nut, write_screw, write_washer
from .materials import FINISHES, write_materials
from .pack import TABLE, read_table, write_pack
from .pegs import write_peg, write_peg_hole
from .scenes import (
    add_floor,
    add_ref,
    footprint,
    new_scene,
    peg_in_hole,
    pin_in_hole,
    place_seated,
    plain_length,
    rest_pose,
    save,
    thread_height,
    under_head,
)
from .usd import quat_axis_angle, stamp_identity
from .variation import ASPECTS, Sampler


@dataclass(frozen=True)
class Part:
    kind: str
    key: str  # size (M8), cell format (AA), pin diameter (6) or peg (round_8, rect_12)
    length: float | None = None  # screws, bolts, cap screws and pins, mm
    property_class: str | None = None  # cap screws: 8.8, 10.9 or 12.9
    hole_class: str | None = None  # a pin's block: H7, G7 or F8

    @property
    def name(self) -> str:
        return asset_name(self.kind, self.key, self.length, self.hole_class)

    @property
    def filename(self) -> str:
        return self.name + (".usdc" if self.kind in ("screw", "bolt", "cap_screw", "nut") else ".usda")


@dataclass
class Result:
    out_dir: str
    parts: list = field(default_factory=list)  # dicts returned by the writers
    scene: str | None = None


# the others: zinc_clear
DEFAULT_FINISH = {"pin": "steel_plain", "pin_block": "steel_plain", "peg": "steel_plain", "peg_hole": "steel_plain"}


def _resolve_dowel(kind, key, length, with_, hole_class):
    d = pin_key(key)
    if hole_class is not None and "pin_block" not in (kind, *with_):
        raise ValueError("--hole-class: only for a pin's block")
    if hole_class is not None and hole_class not in HOLE_CLASSES:
        raise ValueError(f"unknown hole class {hole_class!r}; expected one of {', '.join(HOLE_CLASSES)}")
    if "pin" in (kind, *with_):
        length = float(length or DEFAULT_PIN_LENGTH[d])
        lo, hi = PINS[d]["lengths"]
        if length not in PIN_LENGTHS or not lo <= length <= hi:
            within = [x for x in PIN_LENGTHS if lo <= x <= hi]
            raise ValueError(
                f"pin length {length:g} mm: an ISO 8734 pin of {d} mm is {', '.join(map(str, within))} mm long"
            )
    elif length is not None:
        raise ValueError("--length: a block has no length; give it to its pin")

    def part(k):
        if k == "pin":
            return Part("pin", str(d), length)
        return Part("pin_block", str(d), hole_class=hole_class or DEFAULT_HOLE_CLASS)

    return [part(kind)] + [part(w) for w in with_]


def resolve(kind, key, length=None, with_=(), property_class=None, hole_class=None):
    """The parts of a request: the main part and the related elements asked with `with_`.
    property_class: a cap screw's (8.8, 10.9 or 12.9; default 12.9). hole_class: a pin's block
    (H7, G7 or F8; default F8)."""
    if kind not in KINDS:
        raise ValueError(f"unknown kind {kind!r}; expected one of {', '.join(KINDS)}")
    for w in with_:
        if w not in RELATED[kind]:
            raise ValueError(f"--with {w}: a {kind} can come with {', '.join(RELATED[kind])}")
    if kind in PEGS:
        shape, d = peg_key(key)
        for name, given in (("--length", length), ("--property-class", property_class), ("--hole-class", hole_class)):
            if given is not None:
                raise ValueError(f"{name}: a NIST peg and its hole have one size each")
        return [Part(k, f"{shape}_{d}") for k in (kind, *with_)]
    if kind in DOWELS:
        if property_class is not None:
            raise ValueError("--property-class: only for a cap screw")
        return _resolve_dowel(kind, key, length, with_, hole_class)
    if hole_class is not None:
        raise ValueError("--hole-class: only for a pin's block")
    fast = kind in FASTENERS
    if fast and key not in METRIC:
        raise ValueError(f"unknown size {key!r}; expected one of {', '.join(SIZES)}")
    if not fast and key not in CELLS:
        raise ValueError(f"unknown cell format {key!r}; expected one of {', '.join(CELLS)}")
    if kind == "screw":
        length = float(length or DEFAULT_LENGTH[key])
        if not 2 * METRIC[key]["P"] <= length <= 200:
            raise ValueError(f"screw length {length:g} mm out of range")
    if kind == "bolt":
        length = float(length or DEFAULT_BOLT_LENGTH[key])
        lengths = BOLT[key]["lengths"]
        if not lengths[0] <= length <= lengths[-1]:
            raise ValueError(
                f"bolt length {length:g} mm out of range: an ISO 4014 {key} bolt is {lengths[0]} to {lengths[-1]} mm"
            )
    if kind == "cap_screw":
        length = float(length or DEFAULT_LENGTH[key])
        lengths = CAP_SCREW[key]["lengths"]
        if not lengths[0] <= length <= lengths[-1]:
            raise ValueError(
                f"cap screw length {length:g} mm out of range: an ISO 4762 {key} screw is {lengths[0]} to "
                f"{lengths[-1]} mm"
            )
    if property_class is not None:
        if "cap_screw" not in (kind, *with_):
            raise ValueError("--property-class: only for a cap screw")
        if property_class not in PROPERTY_CLASSES:
            raise ValueError(
                f"unknown property class {property_class!r}; expected one of {', '.join(PROPERTY_CLASSES)}"
            )
    pclass = property_class or DEFAULT_PROPERTY_CLASS

    def part(k, length):
        return Part(k, key, length if k in THREADED else None, pclass if k == "cap_screw" else None)

    parts = [part(kind, length)]
    for w in with_:
        default = DEFAULT_BOLT_LENGTH if w == "bolt" else DEFAULT_LENGTH
        parts.append(part(w, (length or default[key]) if w in THREADED else None))
    return parts


def catalog_parts():
    """Every part of the catalogue: per size a screw, a bolt and a cap screw (default lengths, the
    cap screw of class 12.9), a nut, a washer; every cell and its holder; per pin diameter a pin
    (default length) and its block (default hole class); every NIST peg and its hole."""
    out = []
    for s in SIZES:
        out += [Part("screw", s, float(DEFAULT_LENGTH[s])), Part("nut", s), Part("washer", s)]
        out += [Part("bolt", s, float(DEFAULT_BOLT_LENGTH[s]))]
        out += [Part("cap_screw", s, float(DEFAULT_LENGTH[s]), DEFAULT_PROPERTY_CLASS)]
    for f in CELLS:
        out += [Part("cell", f), Part("holder", f)]
    for d in PIN_DIAMETERS:
        out += [Part("pin", str(d), float(DEFAULT_PIN_LENGTH[d]))]
        out += [Part("pin_block", str(d), hole_class=DEFAULT_HOLE_CLASS)]
    for shape in PEG_SHAPES:
        for d in PEG_SIZES:
            out += [Part("peg", f"{shape}_{d}"), Part("peg_hole", f"{shape}_{d}")]
    return out


def write_part(part, assets_dir, finish="zinc_clear", variation=None, name=None, detail="normal", collider="thread"):
    """Write one part; `name` (file and root prim) and `variation` for an instance."""
    filename = (name + os.path.splitext(part.filename)[1]) if name else part.filename
    path = os.path.join(assets_dir, filename)
    if part.kind == "screw":
        info = write_screw(path, part.key, part.length, finish, variation, name, detail, collider)
    elif part.kind == "bolt":
        info = write_bolt(path, part.key, part.length, finish, variation, name, detail, collider)
    elif part.kind == "cap_screw":
        info = write_cap_screw(
            path, part.key, part.length, finish, variation, name, detail, collider, part.property_class
        )
    elif part.kind == "nut":
        info = write_nut(path, part.key, finish, variation, name, detail, collider)
    elif part.kind == "washer":
        info = write_washer(path, part.key, finish, variation, name, detail=detail, collider=collider)
    elif part.kind == "pin":
        info = write_pin(path, part.key, part.length, finish, variation, name, detail)
    elif part.kind == "pin_block":
        info = write_pin_block(path, part.key, part.hole_class, finish, variation, name, detail)
    elif part.kind == "peg":
        info = write_peg(path, part.key, finish, variation, name, detail)
    elif part.kind == "peg_hole":
        info = write_peg_hole(path, part.key, finish, variation, name, detail)
    elif part.kind == "cell":
        info = write_cell(path, part.key, variation, name)
    else:
        info = write_holder(path, part.key, hv=variation, root_name=name)
    info["file"] = f"assets/{filename}"
    info["instance_of"] = part.name
    return info


def draw(sampler, part, finish):
    """The variation of the next instance of a part."""
    if part.kind in FASTENERS:
        m = METRIC[part.key]
        return sampler.fastener(part.kind, finish, m["P"], m["d"], part.length, part.property_class)
    if part.kind == "pin":
        return sampler.pin(part.key, finish, part.length)
    if part.kind == "pin_block":
        return sampler.pin_block(part.key, part.hole_class, finish)
    if part.kind == "peg":
        return sampler.peg(part.key, finish)
    if part.kind == "peg_hole":
        return sampler.peg_hole(part.key, finish)
    kind = CELLS[part.key]["kind"]
    return sampler.cell(part.key, kind) if part.kind == "cell" else sampler.holder(part.key, kind)


def generate(
    parts,
    out="output",
    set_name=None,
    count=1,
    finish=None,
    seed=1,
    scene=True,
    physics=True,
    vary=ASPECTS,
    defect_rate=0.15,
    detail="normal",
    collider="thread",
    thread_play="class",
    engines=ENGINES,
):
    """Write `count` instances of each part, the material library and a scene. Returns a Result.

    finish: of every part; by default zinc_clear for fasteners, steel_plain for pins and blocks.
    vary: the aspects that vary between instances (tolerance, defect, wear, physics); () writes one
    nominal file per part, placed `count` times in the scene. physics=False writes visual assets
    only: no rigid bodies, colliders, joints or physics scene. collider: "thread" (fasteners screw
    and jam) or "simple" (their envelope alone, for large scenes; see fasteners.COLLIDERS).
    thread_play: how the thread clearance is chosen: "class" (drawn in the 6g / 6H fit), "middle"
    (the middle of the fit for every instance) or "legacy" (the range used before the fit classes).
    engines: the engine layers written beside each file with physics, among ENGINES (contract,
    section 9); Quincaillerie writes "physx" and "newton", and has nothing for "omniphysics"."""
    unknown = set(engines) - set(ENGINES)
    if unknown:
        raise ValueError(f"unknown engine {sorted(unknown)[0]!r}; expected some of {', '.join(ENGINES)}")
    if finish is not None and finish not in FINISHES:
        raise ValueError(f"unknown finish {finish!r}; expected one of {', '.join(FINISHES)}")
    set_name = set_name or parts[0].name
    root = os.path.join(out, set_name)
    assets = os.path.join(root, "assets")
    clear_earlier_set(root)
    os.makedirs(assets, exist_ok=True)
    mat_info = write_materials(os.path.join(root, "materials"))
    res = Result(root)
    vary = tuple(vary)
    sampler = Sampler(seed=seed, vary=vary, defect_rate=defect_rate, thread_play=thread_play)
    instances = {}  # part -> [(name, info)]
    for p in parts:
        n = count if vary else 1
        fin = finish or DEFAULT_FINISH.get(p.kind, "zinc_clear")
        for i in range(n):
            name = f"{p.name}_{i:03d}" if vary else None
            info = write_part(p, assets, fin, draw(sampler, p, fin), name, detail, collider)
            drawn = {k.removeprefix("variation:"): v for k, v in info.items() if k.startswith("variation:")}
            mass = info.get("mass_g")
            measured = {"mass_kg": mass / 1e3 if mass is not None else None, "colliders": info.get("colliders")}
            stamp_identity(os.path.join(root, info["file"]), p.name, seed, vary, drawn, measured)
            if not physics:
                from pxr import Usd

                from .usd import strip_physics

                strip_physics(Usd.Stage.Open(os.path.join(root, info["file"])))
                info.pop("colliders", None)
            engine_layers(os.path.join(root, info["file"]), physics, engines)
            res.parts.append(info)
            instances.setdefault(p, []).append(info)
    if scene:
        res.scene = write_scene(
            os.path.join(root, "scene.usda"), parts, instances, root, count, finish, seed, physics, bool(vary)
        )
        engine_layers(res.scene, physics, engines)
    summary = dict(
        set=set_name,
        parts=len(res.parts),
        by_kind={
            k: sum(1 for p in res.parts if p["kind"] == k) for k in KINDS if any(p["kind"] == k for p in res.parts)
        },
        count=count,
        varied=list(vary),
        defect_rate=defect_rate if "defect" in vary else 0.0,
        defects={
            d: sum(1 for p in res.parts if p.get("variation:defect") == d)
            for d in sorted({p.get("variation:defect", "none") for p in res.parts})
        },
        finish=finish or "per kind",
        collider=collider,
        materials=mat_info,
        scene="scene.usda" if scene else None,
        physics=physics,
    )
    # instances.csv (one row per instance, read back from the files) and manifest.json
    own = ("kind", "size", "format", "length_mm", "family")
    extra = {row["name"]: {k: row[k] for k in own if row.get(k) is not None} for row in res.parts}
    write_pack(root, set_name, seed, vary, summary=summary, extra=extra)
    return res


def clear_earlier_set(root) -> None:
    """Delete the parts an earlier run wrote in this folder, as its table lists them, and its scene, with
    their engine layers and packages. A set of fewer instances, or of other parts, would keep the rest
    among its own. No other file is touched."""
    if not os.path.exists(os.path.join(root, TABLE)):
        return
    for name in {row["file"] for row in read_table(root)} | {"scene.usda"}:
        if name != "scene.usda" and not name.startswith("assets/"):
            continue
        path = os.path.join(root, *name.split("/"))
        stem, _ = os.path.splitext(path)
        for file in (path, *(f"{stem}_{engine}.usda" for engine in ENGINES), f"{stem}.usdz"):
            if os.path.exists(file):
                os.remove(file)


def engine_layers(path, physics, engines) -> None:
    """Leave beside a file the engine layers asked for: the PhysX layer is written with the file
    (physx.py), the Newton layer here, after the file's identity is stamped (newton.py)."""
    stem, _ = os.path.splitext(path)
    if not physics or "physx" not in engines:
        if os.path.exists(f"{stem}_physx.usda"):
            os.remove(f"{stem}_physx.usda")
    if os.path.exists(f"{stem}_newton.usda"):
        os.remove(f"{stem}_newton.usda")
    if physics and "newton" in engines:
        from .newton import write_overlay

        write_overlay(path)


ROW = 25  # instances of one part side by side in the scene, before a new row


def write_scene(path, parts, instances, root, count=1, finish="zinc_clear", seed=1, physics=True, varied=True):
    """Lay every instance out on the floor, in rows by part (at most ROW of them side by side), with
    random yaw (nominal parts: `count` copies); then the assemblies that the parts allow (screw +
    washer + nut of one size, cell + holder of one format), made of instances without defects. The
    floor covers them all."""
    from .usd import qmul

    rng = np.random.default_rng(seed)
    st = new_scene(path, floor=False, physics=physics)
    by = {(p.kind, p.key): p for p in parts}
    y = reach = 0.0
    for p in parts:
        w, d = footprint(p.kind, p.key, p.length)
        w, d = w + 0.01, d + 0.01
        off, q0 = rest_pose(p.kind, p.key)
        files = [os.path.join(root, i["file"]) for i in instances[p]]
        names = [i["name"] for i in instances[p]]
        for i in range(count):
            yaw = rng.uniform(0, 2 * np.pi) if p.kind in FASTENERS else 0.0
            q = qmul(quat_axis_angle((0, 0, 1), yaw), q0)
            pos = ((i % ROW) * w + off[0], y + (i // ROW) * d + off[1], off[2])
            fin = None if varied or p.kind not in FASTENERS else finish
            k = i if varied else 0
            prim = names[k] if varied else f"{p.name}_{i:03d}"
            add_ref(st, prim, files[k], pos, q, fin)
        y += d * ((count - 1) // ROW + 1)
        reach = max(reach, min(count, ROW) * w)

    def sound(part):  # an instance without a defect, for the assemblies
        for info in instances[part]:
            if info.get("variation:defect", "none") == "none":
                return os.path.join(root, info["file"])
        return os.path.join(root, instances[part][0]["file"])

    y += 0.01
    x = 0.0
    for p in parts:
        # one assembly per size: with the screw, else the bolt, else the cap screw of that size
        first = next(k for k in THREADED if (k, p.key) in by) if p.kind in THREADED else None
        if p.kind == first and ("nut", p.key) in by:
            t = METRIC[p.key]
            k = under_head(sound(p))  # the screw stands on its head; its own head height
            add_ref(st, f"assembly_{p.name}", sound(p), (x, y, 0), (1, 0, 0, 0))
            h = 0.0
            if ("washer", p.key) in by:
                pw = by[("washer", p.key)]
                add_ref(st, f"assembly_{pw.name}", sound(pw), (x, y, k), (1, 0, 0, 0))
                h = t["washer"][2] * 1e-3
            pn = by[("nut", p.key)]
            # first whole pitch above the washer, and on a bolt above its plain shank
            h = max(h, plain_length(sound(p)))
            n = int(np.ceil(h / (t["P"] * 1e-3) + 1e-9)) + 1
            add_ref(st, f"assembly_{pn.name}", sound(pn), (x, y, k + thread_height(p.key, n)), (1, 0, 0, 0))
            x += max(t["s"], t["washer"][1]) * 1e-3 * 1.5
        if p.kind == "holder" and ("cell", p.key) in by:
            w, d = footprint("holder", p.key)
            hp = (x + w / 2, y + d / 2, 0.0)
            add_ref(st, f"assembly_{p.name}", sound(p), hp)
            place_seated(
                st, f"assembly_{p.name}", f"assembly_{by[('cell', p.key)].name}", sound(by[("cell", p.key)]), p.key, hp
            )
            x += w + 0.01
        if p.kind == "pin_block" and ("pin", p.key) in by:
            block, pin = sound(p), sound(by[("pin", p.key)])
            side = footprint("pin_block", p.key)[0]
            bp = (x + side / 2, y + side / 2, 0.0)
            add_ref(st, f"assembly_{p.name}", block, bp)
            add_ref(st, f"assembly_{by[('pin', p.key)].name}", pin, (bp[0], bp[1], pin_in_hole(pin, block)))
            x += side + 0.01
        if p.kind == "peg_hole" and ("peg", p.key) in by:
            block, peg = sound(p), sound(by[("peg", p.key)])
            side = footprint("peg_hole", p.key)[0]
            bp = (x + side / 2, y + side / 2, 0.0)
            add_ref(st, f"assembly_{p.name}", block, bp)
            add_ref(st, f"assembly_{by[('peg', p.key)].name}", peg, (bp[0], bp[1], peg_in_hole(block)))
            x += side + 0.01
    if physics:  # the floor covers every row, however many instances
        add_floor(st, reach=(max(reach, x) + 0.05, y + 0.1))
    path = save(st)
    if physics:  # the scene's PhysX layer references the layer of each part (physx.py)
        from .physx import write_overlay

        write_overlay(path)
    else:
        stem, _ = os.path.splitext(path)
        if os.path.exists(f"{stem}_physx.usda"):
            os.remove(f"{stem}_physx.usda")
    return path
