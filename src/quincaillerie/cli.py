"""Command line: quincaillerie list | generate | sim-test | blender-test | blender-addon."""

from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path

from primvaria_contract import simready, usdz

from . import __version__
from .catalog import (
    BOLT,
    CAP_SCREW,
    CELLS,
    DEFAULT_BOLT_LENGTH,
    DEFAULT_HOLE_CLASS,
    DEFAULT_LENGTH,
    DEFAULT_PIN_LENGTH,
    DEFAULT_PROPERTY_CLASS,
    HOLE_CLASSES,
    KINDS,
    LENGTHS,
    METRIC,
    PEG_HOLE_DEPTH,
    PEG_HOLE_HEIGHT,
    PEG_HOLE_SIDE,
    PEG_LENGTH,
    PEG_SIZES,
    PIN_LENGTHS,
    PINS,
    PROPERTY_CLASSES,
    RECT_PEGS,
    RELATED,
    ROUND_PEGS,
    SIZES,
)
from .contract import ENGINES, engine_list
from .fasteners import COLLIDERS
from .materials import FINISHES
from .variation import ASPECTS, THREAD_PLAY

# SimReady (PRV-66): what each kind is, for the export's metadata (Wikidata, checked by
# hand). A bolt is a threaded fastener used with a nut; the forward direction is the axis.
SIMREADY = {
    "screw": ("screw", "Q11022", (0.0, 0.0, 1.0)),
    "cap_screw": ("screw", "Q11022", (0.0, 0.0, 1.0)),
    "bolt": ("threaded fastener", "Q7797167", (0.0, 0.0, 1.0)),
    "nut": ("nut", "Q190977", (0.0, 0.0, 1.0)),
    "washer": ("washer", "Q637321", (0.0, 0.0, 1.0)),
    "cell": ("battery", "Q267298", (0.0, 0.0, 1.0)),
    "holder": ("battery holder", "Q4869892", (1.0, 0.0, 0.0)),
}


def _aspects(names):
    """The type of --no-vary: a comma-separated list of aspect names, each one known."""

    def parse(text: str) -> tuple:
        got = tuple(t.strip() for t in text.split(",") if t.strip())
        unknown = [t for t in got if t not in names]
        if unknown:
            raise argparse.ArgumentTypeError(f"unknown aspect {', '.join(unknown)}: expected some of {','.join(names)}")
        return got

    return parse


def cmd_list(args):
    print("Fasteners (metric coarse thread), sizes:", " ".join(SIZES))
    head = ("size", "pitch", "hex s", "head k", "nut m", "washer d1 x d2 x h")
    print("  {:5s} {:>6s} {:>6s} {:>7s} {:>6s} {:>20s}  default screw".format(*head))
    for s, t in METRIC.items():
        w = "x".join(f"{x:g}" for x in t["washer"])
        row = f"  {s:5s} {t['P']:6.2f} {t['s']:6.1f} {t['k']:7.1f} {t['m']:6.1f} {w:>20s}"
        print(f"{row}  ISO4017_{s}x{DEFAULT_LENGTH[s]}")
    print("  screw lengths (mm):", " ".join(map(str, LENGTHS)), "(any length from 2 pitches to 200 mm)")
    print("  bolts (ISO 4014, plain shank under the head), lengths (mm) and default:")
    for s, b in BOLT.items():
        print(
            f"    {s:5s} {b['lengths'][0]:g} to {b['lengths'][-1]:g}, thread b {b['b']:g}",
            f" ISO4014_{s}x{DEFAULT_BOLT_LENGTH[s]}",
        )
    print("  cap screws (ISO 4762), lengths (mm), threaded to the head up to, socket s and default:")
    for s, c in CAP_SCREW.items():
        print(
            f"    {s:5s} {c['lengths'][0]:g} to {c['lengths'][-1]:g}, full thread to {c['full_to']:g},",
            f"s {c['socket']:g} ",
            f" ISO4762_{s}x{DEFAULT_LENGTH[s]}",
        )
    print("  property classes (cap screws):", " ".join(PROPERTY_CLASSES), f"(default {DEFAULT_PROPERTY_CLASS})")
    print("  finishes:", " ".join(FINISHES))
    print("Dowel pins (ISO 8734, m6), diameters (mm), lengths (mm) and default; a block with one reamed hole:")
    for d, p in PINS.items():
        lo, hi = p["lengths"]
        lengths = [x for x in PIN_LENGTHS if lo <= x <= hi]
        print(f"  {d:3d}  {lengths[0]} to {lengths[-1]}, chamfer {p['c']:g}  ISO8734_{d}x{DEFAULT_PIN_LENGTH[d]}")
    print("  hole classes (pin_block):", " ".join(HOLE_CLASSES), f"(default {DEFAULT_HOLE_CLASS})")
    print(f"NIST task board pegs (Factory sizes, {PEG_LENGTH:g} mm long) and their blind holes (peg, peg_hole):")
    for d in PEG_SIZES:
        r = RECT_PEGS[d]
        print(
            f"  round_{d:<3d} g6 rod, hole {ROUND_PEGS[d]['hole']:<6g}  "
            f"rect_{d:<3d} {r['b']} x {r['h']} key steel, hole {r['hole'][0]:g} x {r['hole'][1]:g}"
        )
    print(
        f"  holes {PEG_HOLE_DEPTH:g} mm deep in a block of {PEG_HOLE_SIDE:g} x {PEG_HOLE_SIDE:g}"
        f" x {PEG_HOLE_HEIGHT:g} mm"
    )
    print("Cells and holders, formats:")
    for f, c in CELLS.items():
        dims = (
            f"d {c['d']} x L {c['L']}"
            if "L" in c and "d" in c
            else (f"{c['L']} x {c['W']} x {c['T']}" if c["kind"] == "nine_volt" else f"d {c['d']} x h {c['h']}")
        )
        print(f"  {f:7s} {c['iec']:9s} {c['volts']:4.1f} V  {dims:16s} mm  {c['mass']:6.1f} g  holder: {c['kind']}")
    print("Kinds:", ", ".join(KINDS), "| --with:", "; ".join(f"{k}: {', '.join(v)}" for k, v in RELATED.items()))
    return 0


def cmd_generate(args):
    simready.check_arguments(args)
    from .generator import catalog_parts, generate, resolve

    t0 = time.time()
    if args.kind == "all":
        parts = catalog_parts()
        set_name = "catalog"
    else:
        if not args.key:
            print(
                "generate: give a size (screw, bolt, cap_screw, nut, washer), a cell format (cell, holder) "
                "a pin diameter (pin, pin_block) or a peg (peg, peg_hole: round_8, rect_12...)",
                file=sys.stderr,
            )
            return 2
        with_ = [w for w in (args.with_ or "").split(",") if w]
        parts = resolve(args.kind, args.key, args.length, with_, args.property_class, args.hole_class)
        set_name = None
    res = generate(
        parts,
        args.out,
        set_name,
        count=args.count,
        finish=args.finish,
        seed=args.seed,
        scene=not args.no_scene,
        physics=not args.no_physics,
        vary=() if args.nominal else tuple(a for a in ASPECTS if a not in args.no_vary),
        defect_rate=args.defect_rate,
        detail=args.detail,
        collider=args.collider,
        thread_play=args.thread_play,
        engines=args.engines,
    )
    print(f"{len(res.parts)} assets in {res.out_dir}/assets ({time.time() - t0:.1f}s)")
    if len(res.parts) > 12:  # a summary, not every line
        from collections import Counter

        print("  defects:", dict(Counter(p.get("variation:defect", "none") for p in res.parts)))
        res.parts = res.parts[:6]
    for p in res.parts:
        extra = f", {p['colliders']} collision pieces" if "colliders" in p else ""
        print(
            f"  {p['name']:22s} {p['kind']:7s} {p['mass_g']:8.2f} g{extra}"
            if "mass_g" in p
            else f"  {p['name']:22s} {p['kind']}"
        )
    if res.scene:
        print(f"scene: {res.scene}")
    if args.usdz:
        for package in usdz.package_pack(res.out_dir):
            print(f"package {package}")
    if args.simready:
        files = simready.export_pack(
            res.out_dir, author=args.author, license=args.license, describe=simready.by_class(SIMREADY)
        )
        print(f"simready: {len(files)} assets in {Path(res.out_dir) / 'simready'}")
    return 0


def cmd_sim_test(args):
    from .sim.checks import sim_test

    rows = sim_test(
        args.dir,
        insertions=not args.no_insertion,
        screw=args.screwing,
        only=args.only,
        defects=args.defects,
        scene=args.scene,
    )
    return 0 if all(r["ok"] for r in rows) else 1


def cmd_blender_test(args):
    from .blender.checks import blender_test

    rows = blender_test(args.dir, mode=args.mode, blender=args.blender, only=args.only)
    return 0 if (all(r["ok"] for r in rows) or args.mode == "naive") else 1


def cmd_blender_addon(args):
    from .blender import write_addon

    path = write_addon(args.out)
    if path.endswith(".zip"):
        print(f"written {path}: in Blender, Edit > Preferences > Get Extensions > Install from Disk")
    else:
        print(f"written {path}: in Blender, Edit > Preferences > Add-ons > Install from Disk (legacy add-on),")
        print("or run it from the Scripting workspace, or headless: blender -b -P", path, "-- file.usda")
    print("then File > Import > Universal Scene Description: rigid bodies and joints are set up on import")
    return 0


def build_parser():
    p = argparse.ArgumentParser(prog="quincaillerie", description="Standard hardware assets generator for Physical AI.")
    p.add_argument("--version", action="version", version=f"quincaillerie {__version__}")
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("list", help="sizes, formats, finishes").set_defaults(func=cmd_list)
    g = sub.add_parser("generate", help="write assets, materials and a scene")
    g.add_argument("kind", choices=list(KINDS) + ["all"], help="part kind, or 'all' for the whole catalogue")
    g.add_argument(
        "key",
        nargs="?",
        help="size (M3..M12, M16, M20) for screw/bolt/cap_screw/nut/washer, "
        "format (AA, 18650, CR2032...) for cell/holder, diameter (2..20 mm) for pin/pin_block, "
        "round_4..16 or rect_4..16 for peg/peg_hole",
    )
    g.add_argument("--length", type=float, help="screw, bolt, cap screw or pin length in mm (default: per size)")
    g.add_argument(
        "--hole-class",
        choices=list(HOLE_CLASSES),
        help=f"the hole of a pin's block (default {DEFAULT_HOLE_CLASS}): H7, the seat dowels are pressed into; "
        "G7; F8, the pin slides in",
    )
    g.add_argument(
        "--property-class",
        choices=list(PROPERTY_CLASSES),
        help=f"a cap screw's property class (default {DEFAULT_PROPERTY_CLASS}): 12.9 is threaded 5g6g, the others 6g",
    )
    g.add_argument(
        "--with",
        dest="with_",
        metavar="KINDS",
        help="related elements, comma-separated: nut,washer / holder / cell / pin_block / pin / peg_hole / peg",
    )
    g.add_argument("--count", type=int, default=1, help="distinct instances of each part (default 1)")
    g.add_argument(
        "--nominal", action="store_true", help="no variation: the nominal part (--count copies in the scene)"
    )
    g.add_argument(
        "--no-vary",
        metavar="ASPECTS",
        type=_aspects(ASPECTS),
        default=(),
        help="aspects that stay nominal, comma-separated: " + ",".join(ASPECTS),
    )
    g.add_argument("--defect-rate", type=float, default=0.15, help="share of instances with a defect (default 0.15)")
    g.add_argument(
        "--thread-play",
        choices=THREAD_PLAY,
        default="class",
        help="thread clearance: class (default; drawn in the 6g / 6H fit), middle (the middle of the fit for "
        "every instance, whatever the seed) or legacy (the range used before the fit classes)",
    )
    g.add_argument("--detail", choices=["low", "normal", "high"], default="normal", help="visual mesh resolution")
    g.add_argument(
        "--collider",
        choices=COLLIDERS,
        default="thread",
        help="collision of fasteners: thread (default; nuts screw on, crushed threads jam) or simple "
        "(the envelope alone: for large scenes where parts only fall, pile up and are grasped)",
    )
    g.add_argument(
        "--finish",
        choices=FINISHES,
        help="finish of every part (default: zinc_clear for fasteners, steel_plain for pins, pegs and blocks)",
    )
    g.add_argument("--seed", type=int, default=1)
    g.add_argument("--out", default="output")
    g.add_argument("--no-scene", action="store_true", help="assets and materials only")
    g.add_argument("--no-physics", action="store_true", help="visual assets only: no rigid bodies, colliders or joints")
    g.add_argument(
        "--engines",
        type=engine_list,
        default=ENGINES,
        metavar="LIST",
        help=f"engine layers written beside each file, comma-separated, or none (default: {','.join(ENGINES)})",
    )
    g.add_argument(
        "--usdz",
        action="store_true",
        help="also write the pack's file as one .usdz package, with what it depends on and its engine layers",
    )
    simready.add_arguments(g)
    g.set_defaults(func=cmd_generate)
    s = sub.add_parser("sim-test", help="MuJoCo checks of a generated set")
    s.add_argument("dir")
    s.add_argument("--no-insertion", action="store_true", help="skip the cell insertion tests")
    s.add_argument("--screwing", action="store_true", help="also screw each nut on its screw (slow)")
    s.add_argument("--defects", action="store_true", help="check that crushed threads jam a nut (slow)")
    s.add_argument("--scene", action="store_true", help="also let the whole scene.usda settle under gravity")
    s.add_argument("--only", help="run the tests whose name contains this text")
    s.set_defaults(func=cmd_sim_test)
    b = sub.add_parser("blender-test", help="the same gravity checks in Blender")
    b.add_argument("dir")
    b.add_argument(
        "--mode", choices=["setup", "naive"], default="setup", help="setup: with the import script; naive: by hand"
    )
    b.add_argument("--blender", help="Blender executable (default: the bpy module, or blender on the PATH)")
    b.add_argument("--only")
    b.set_defaults(func=cmd_blender_test)
    c = sub.add_parser("blender-addon", help="write the Blender add-on (physics set up on USD import)")
    c.add_argument("--out", default="quincaillerie_physics.zip", help=".zip (extension) or .py (add-on or script)")
    c.set_defaults(func=cmd_blender_addon)
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        return args.func(args)
    except ValueError as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
