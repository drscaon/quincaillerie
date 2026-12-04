"""What Quincaillerie can generate: metric fasteners, dowel pins and their blocks, the pegs and holes of
the NIST task board, battery cells and their holders.

Every physical value here names its source in sources.py (docs/sources.md): fastener dimensions and
their tolerances from public tables of ISO 4017, ISO 4032 and ISO 7089 (the standards themselves
were not consulted, so every dimension is marked "nominal" in the assets); cell dimensions, their
limits and masses from manufacturers' datasheets; what no datasheet gives (a holder's contact force,
a spring's preload) is marked as an estimate there.
"""

from __future__ import annotations

# Metric coarse threads (ISO 261 sizes): major diameter d, pitch P, hex across flats s,
# hex head height k (ISO 4017 hex head screw), nut height m (ISO 4032 hex nut),
# plain washer d1 x d2 x h (ISO 7089, normal series). All in mm.
METRIC = {
    "M3": dict(d=3.0, P=0.5, s=5.5, k=2.0, m=2.4, washer=(3.2, 7.0, 0.5)),
    "M4": dict(d=4.0, P=0.7, s=7.0, k=2.8, m=3.2, washer=(4.3, 9.0, 0.8)),
    "M5": dict(d=5.0, P=0.8, s=8.0, k=3.5, m=4.7, washer=(5.3, 10.0, 1.0)),
    "M6": dict(d=6.0, P=1.0, s=10.0, k=4.0, m=5.2, washer=(6.4, 12.0, 1.6)),
    "M8": dict(d=8.0, P=1.25, s=13.0, k=5.3, m=6.8, washer=(8.4, 16.0, 1.6)),
    "M10": dict(d=10.0, P=1.5, s=16.0, k=6.4, m=8.4, washer=(10.5, 20.0, 2.0)),
    "M12": dict(d=12.0, P=1.75, s=18.0, k=7.5, m=10.8, washer=(13.0, 24.0, 2.5)),
    "M16": dict(d=16.0, P=2.0, s=24.0, k=10.0, m=14.8, washer=(17.0, 30.0, 3.0)),
    "M20": dict(d=20.0, P=2.5, s=30.0, k=12.5, m=18.0, washer=(21.0, 37.0, 3.0)),
}
# product grade A tolerances (mm): s from s_min to s, k from k_min to k_max, m from m_min to m,
# the washer's h within washer_h; a nut's s from nut_s_min where the nut's table differs from the
# screw's (M20: a grade A head, 29.67, a nut, 29.16)
TOLERANCES = {
    "M3": dict(s_min=5.32, k_min=1.875, k_max=2.125, m_min=2.15, washer_h=(0.45, 0.55)),
    "M4": dict(s_min=6.78, k_min=2.675, k_max=2.925, m_min=2.9, washer_h=(0.7, 0.9)),
    "M5": dict(s_min=7.78, k_min=3.35, k_max=3.65, m_min=4.4, washer_h=(0.9, 1.1)),
    "M6": dict(s_min=9.78, k_min=3.85, k_max=4.15, m_min=4.9, washer_h=(1.4, 1.8)),
    "M8": dict(s_min=12.73, k_min=5.15, k_max=5.45, m_min=6.44, washer_h=(1.4, 1.8)),
    "M10": dict(s_min=15.73, k_min=6.22, k_max=6.58, m_min=8.04, washer_h=(1.8, 2.2)),
    "M12": dict(s_min=17.73, k_min=7.32, k_max=7.68, m_min=10.37, washer_h=(2.3, 2.7)),
    "M16": dict(s_min=23.67, k_min=9.82, k_max=10.18, m_min=14.1, washer_h=(2.7, 3.3)),
    "M20": dict(s_min=29.67, k_min=12.285, k_max=12.715, m_min=16.9, washer_h=(2.7, 3.3), nut_s_min=29.16),
}
SIZES = list(METRIC)
# preferred lengths of fully threaded hex head screws (mm), and the default length per size
LENGTHS = [6, 8, 10, 12, 16, 20, 25, 30, 35, 40, 45, 50, 55, 60]
# M16 and M20 keep M12's proportions (40 mm, 3.3 d; a bolt 70 mm, 5.8 d), rounded to a standard length
DEFAULT_LENGTH = {"M3": 12, "M4": 16, "M5": 20, "M6": 20, "M8": 30, "M10": 35, "M12": 40, "M16": 55, "M20": 65}
# length tolerance of an ISO 4017 screw, product grade A: (longest nominal length, ± mm)
LENGTH_TOLERANCE = (
    (3, 0.2),
    (6, 0.24),
    (10, 0.29),
    (16, 0.35),
    (30, 0.42),
    (50, 0.5),
    (80, 0.6),
    (120, 0.7),
    (150, 0.8),
)


# Under the head of a hex head screw (ISO 4017) or bolt (ISO 4014), product grade A (mm): the
# bearing face's diameter dw (from dw_min up to s_min, so that it stays inside the hex) and height c
# (c_min to c_max), the fillet radius r (r_min to r_max = (da_max - d) / 2, da being the fillet's
# largest diameter). The standards give limits only: a nominal part takes the middle of each range.
UNDER_HEAD = {
    "M3": dict(dw_min=4.57, c=(0.15, 0.40), r_min=0.1, da_max=3.6),
    "M4": dict(dw_min=5.88, c=(0.15, 0.40), r_min=0.2, da_max=4.7),
    "M5": dict(dw_min=6.88, c=(0.15, 0.50), r_min=0.2, da_max=5.7),
    "M6": dict(dw_min=8.88, c=(0.15, 0.50), r_min=0.25, da_max=6.8),
    "M8": dict(dw_min=11.63, c=(0.15, 0.60), r_min=0.4, da_max=9.2),
    "M10": dict(dw_min=14.63, c=(0.15, 0.60), r_min=0.4, da_max=11.2),
    "M12": dict(dw_min=16.63, c=(0.15, 0.60), r_min=0.6, da_max=13.7),
    "M16": dict(dw_min=22.49, c=(0.20, 0.80), r_min=0.6, da_max=17.7),
    "M20": dict(dw_min=28.19, c=(0.20, 0.80), r_min=0.8, da_max=22.4),
}
# Hex head bolts, ISO 4014 (partially threaded), product grade A: thread length b (reference, for
# nominal lengths up to 125 mm), the plain shank's smallest diameter ds_min (its largest is d) and
# the nominal lengths the table gives for each size. The plain shank is not a free parameter: its
# length lies between ls_min and lg_max, both set by the size and the nominal length (plain_range).
BOLT = {
    "M3": dict(b=12.0, ds_min=2.86, lengths=(20, 25, 30)),
    "M4": dict(b=14.0, ds_min=3.82, lengths=(25, 30, 35, 40)),
    "M5": dict(b=16.0, ds_min=4.82, lengths=(25, 30, 35, 40, 45, 50)),
    "M6": dict(b=18.0, ds_min=5.82, lengths=(30, 35, 40, 45, 50, 55, 60)),
    "M8": dict(b=22.0, ds_min=7.78, lengths=(40, 45, 50, 55, 60, 65, 70, 80)),
    "M10": dict(b=26.0, ds_min=9.78, lengths=(45, 50, 55, 60, 65, 70, 80, 90, 100)),
    "M12": dict(b=30.0, ds_min=11.73, lengths=(50, 55, 60, 65, 70, 80, 90, 100, 110, 120)),
    "M16": dict(b=38.0, ds_min=15.73, lengths=(65, 70, 80, 90, 100, 110, 120)),
    "M20": dict(b=46.0, ds_min=19.67, lengths=(80, 90, 100, 110, 120)),
}
DEFAULT_BOLT_LENGTH = {"M3": 25, "M4": 30, "M5": 35, "M6": 40, "M8": 50, "M10": 60, "M12": 70, "M16": 90, "M20": 120}


# Hexagon socket head cap screws, ISO 4762 (plain head), product grade A, from a public excerpt of
# JIS B 1176 (which corresponds to ISO 4762:2004), in mm: thread length b (reference), head diameter
# dk and height k (min, max; k max = d), the hex socket's nominal across flats (socket) and its
# limits s (min, max for classes 8.8 and 10.9,
# max for 12.9) and depth t (t_min; t stops short of the wall under the socket, w_min), the top
# edge's chamfer v (up to v_max), the bearing diameter dw_min under the head, the shank's smallest
# diameter ds_min, the nominal lengths and the longest one threaded to the head (full_to): a longer
# screw has a plain shank, as a bolt (plain_range).
CAP_SCREW = {
    "M3": dict(
        socket=2.5,
        b=18.0,
        dk=(5.32, 5.5),
        k=(2.86, 3.0),
        s=(2.52, 2.58, 2.56),
        t_min=1.3,
        w_min=1.15,
        v_max=0.3,
        dw_min=5.07,
        ds_min=2.86,
        lengths=(5, 6, 8, 10, 12, 16, 20, 25, 30),
        full_to=20,
    ),
    "M4": dict(
        socket=3.0,
        b=20.0,
        dk=(6.78, 7.0),
        k=(3.82, 4.0),
        s=(3.02, 3.08, 3.08),
        t_min=2.0,
        w_min=1.4,
        v_max=0.4,
        dw_min=6.53,
        ds_min=3.82,
        lengths=(6, 8, 10, 12, 16, 20, 25, 30, 35, 40),
        full_to=25,
    ),
    "M5": dict(
        socket=4.0,
        b=22.0,
        dk=(8.28, 8.5),
        k=(4.82, 5.0),
        s=(4.02, 4.095, 4.095),
        t_min=2.5,
        w_min=1.9,
        v_max=0.5,
        dw_min=8.03,
        ds_min=4.82,
        lengths=(8, 10, 12, 16, 20, 25, 30, 35, 40, 45, 50),
        full_to=25,
    ),
    "M6": dict(
        socket=5.0,
        b=24.0,
        dk=(9.78, 10.0),
        k=(5.70, 6.0),
        s=(5.02, 5.14, 5.095),
        t_min=3.0,
        w_min=2.3,
        v_max=0.6,
        dw_min=9.38,
        ds_min=5.82,
        lengths=(10, 12, 16, 20, 25, 30, 35, 40, 45, 50, 55, 60),
        full_to=30,
    ),
    "M8": dict(
        socket=6.0,
        b=28.0,
        dk=(12.73, 13.0),
        k=(7.64, 8.0),
        s=(6.02, 6.14, 6.095),
        t_min=4.0,
        w_min=3.3,
        v_max=0.8,
        dw_min=12.33,
        ds_min=7.78,
        lengths=(12, 16, 20, 25, 30, 35, 40, 45, 50, 55, 60, 65, 70, 80),
        full_to=35,
    ),
    "M10": dict(
        socket=8.0,
        b=32.0,
        dk=(15.73, 16.0),
        k=(9.64, 10.0),
        s=(8.025, 8.175, 8.115),
        t_min=5.0,
        w_min=4.0,
        v_max=1.0,
        dw_min=15.33,
        ds_min=9.78,
        lengths=(16, 20, 25, 30, 35, 40, 45, 50, 55, 60, 65, 70, 80, 90, 100),
        full_to=40,
    ),
    "M12": dict(
        socket=10.0,
        b=36.0,
        dk=(17.73, 18.0),
        k=(11.57, 12.0),
        s=(10.025, 10.175, 10.115),
        t_min=6.0,
        w_min=4.8,
        v_max=1.2,
        dw_min=17.23,
        ds_min=11.73,
        lengths=(20, 25, 30, 35, 40, 45, 50, 55, 60, 65, 70, 80, 90, 100, 110, 120),
        full_to=50,
    ),
    # M16 and M20: the tables go on to 160 and 200 mm; the lengths here stop at 150 mm, the longest
    # whose product grade A length tolerance the sources give (LENGTH_TOLERANCE)
    "M16": dict(
        socket=14.0,
        b=44.0,
        dk=(23.67, 24.0),
        k=(15.57, 16.0),
        s=(14.032, 14.212, 14.142),
        t_min=8.0,
        w_min=6.8,
        v_max=1.6,
        dw_min=23.17,
        ds_min=15.73,
        lengths=(25, 30, 35, 40, 45, 50, 55, 60, 65, 70, 80, 90, 100, 110, 120, 130, 140, 150),
        full_to=60,
    ),
    "M20": dict(
        socket=17.0,
        b=52.0,
        dk=(29.67, 30.0),
        k=(19.48, 20.0),
        s=(17.05, 17.23, 17.23),  # from M20 the table gives one s max for every property class
        t_min=10.0,
        w_min=8.6,
        v_max=2.0,
        dw_min=28.87,
        ds_min=19.67,
        lengths=(30, 35, 40, 45, 50, 55, 60, 65, 70, 80, 90, 100, 110, 120, 130, 140, 150),
        full_to=70,
    ),
}
PROPERTY_CLASSES = ("8.8", "10.9", "12.9")
DEFAULT_PROPERTY_CLASS = "12.9"


def socket_s_max(size: str, property_class: str = DEFAULT_PROPERTY_CLASS) -> float:
    """The largest across flats of a cap screw's hex socket: the table gives one for 12.9 and one
    for the other classes."""
    s = CAP_SCREW[size]["s"]
    return s[2] if property_class == "12.9" else s[1]


def plain_range(size: str, length_mm: float, kind: str = "bolt") -> tuple[float, float]:
    """(ls_min, lg_max) of an ISO 4014 bolt or a long ISO 4762 cap screw (mm): lg_max = l - b,
    ls_min = lg_max - 5 P. The plain shank ends between the two; the thread runs from there to the
    tip."""
    b = (CAP_SCREW if kind == "cap_screw" else BOLT)[size]["b"]
    lg = length_mm - b
    return lg - 5 * METRIC[size]["P"], lg


def has_plain_shank(kind: str, size: str, length_mm: float) -> bool:
    """A bolt always has one; a cap screw when it is longer than its size's fully threaded lengths."""
    return kind == "bolt" or (kind == "cap_screw" and length_mm > CAP_SCREW[size]["full_to"])


def fillet_range(size: str) -> tuple[float, float]:
    """(r_min, r_max) of the fillet under the head (mm), r_max = (da_max - d) / 2."""
    u = UNDER_HEAD[size]
    return u["r_min"], (u["da_max"] - METRIC[size]["d"]) / 2


def length_tolerance(length_mm: float) -> float:
    """± mm of a screw of that nominal length (the tolerance of the next listed length up)."""
    for longest, tol in LENGTH_TOLERANCE:
        if length_mm <= longest:
            return tol
    return LENGTH_TOLERANCE[-1][1]


# Dowel pins, ISO 8734 (parallel pins of hardened steel and martensitic stainless steel, nominal
# diameter in m6), d from 2 to 20 mm (the standard also has 1, 1.5 and 2.5 mm), in mm: the chamfer c
# at the leading end (the tables give it as approximate, "c ≈") and the shortest and longest
# commercial nominal lengths. The other end is crowned: radius about d, over an axial length `crown`
# (DIN 6325, which ISO 8734 replaced: ISO 8734's own crown is not in a public table). The chamfer is
# cut at 15 degrees to the axis.
PINS = {
    2: dict(c=0.35, crown=0.18, lengths=(5, 20)),
    3: dict(c=0.5, crown=0.3, lengths=(8, 30)),
    4: dict(c=0.63, crown=0.4, lengths=(10, 40)),
    5: dict(c=0.8, crown=0.5, lengths=(12, 50)),
    6: dict(c=1.2, crown=0.6, lengths=(14, 60)),
    8: dict(c=1.6, crown=0.8, lengths=(18, 80)),
    10: dict(c=2.0, crown=1, lengths=(22, 100)),
    12: dict(c=2.5, crown=1.3, lengths=(26, 100)),
    16: dict(c=3.0, crown=1.7, lengths=(40, 100)),
    20: dict(c=3.5, crown=2, lengths=(50, 100)),
}
PIN_DIAMETERS = tuple(PINS)
PIN_CHAMFER_DEG = 15.0
# the nominal lengths of the ISO 8734 table (mm), and their tolerance: (longest nominal length, ± mm)
PIN_LENGTHS = (
    3,
    4,
    5,
    6,
    8,
    10,
    12,
    14,
    16,
    18,
    20,
    22,
    24,
    26,
    28,
    30,
    32,
    35,
    40,
    45,
    50,
    55,
    60,
    65,
    70,
    75,
    80,
    85,
    90,
    95,
    100,
)
PIN_LENGTH_TOLERANCE = ((10, 0.25), (50, 0.5), (100, 0.75))
# three times the diameter, the nearest standard length (a choice, see sources.NOT_PHYSICAL)
DEFAULT_PIN_LENGTH = {2: 6, 3: 10, 4: 12, 5: 16, 6: 18, 8: 24, 10: 30, 12: 35, 16: 50, 20: 60}

# ISO 286 limits (µm) by diameter step (over lo, up to and including hi, mm): the pin's m6 (lower,
# upper deviation), and the hole classes a block can be reamed to: H7 (the seat dowels are pressed
# into), G7, F8 (looser). The m6 pin is a little over its nominal size: with H7 it is a transition
# fit, with G7 too, and with F8 almost always a clearance.
ISO286_STEPS = ((0, 3), (3, 6), (6, 10), (10, 18), (18, 30))
PIN_M6 = {(0, 3): (2, 8), (3, 6): (4, 12), (6, 10): (6, 15), (10, 18): (7, 18), (18, 30): (8, 21)}
HOLE_LIMITS = {
    "H7": {(0, 3): (0, 10), (3, 6): (0, 12), (6, 10): (0, 15), (10, 18): (0, 18), (18, 30): (0, 21)},
    "G7": {(0, 3): (2, 12), (3, 6): (4, 16), (6, 10): (5, 20), (10, 18): (6, 24), (18, 30): (7, 28)},
    "F8": {(0, 3): (6, 20), (3, 6): (10, 28), (6, 10): (13, 35), (10, 18): (16, 43), (18, 30): (20, 53)},
}
HOLE_CLASSES = tuple(HOLE_LIMITS)
DEFAULT_HOLE_CLASS = "F8"
# the 45 degree chamfer at the entry of a block's hole (mm): dowel hole design guides, not a standard
HOLE_CHAMFER_MM = (0.2, 0.4)
# the block a pin goes into: a steel square of 4 d, 1.5 d thick, with one reamed through hole (a
# choice, see sources.NOT_PHYSICAL): a pin of the default length stands half in it, on the floor
BLOCK_SIDE = 4.0
BLOCK_THICKNESS = 1.5


def iso286_step(d_mm: float) -> tuple:
    """The ISO 286 diameter step a nominal size falls in: over lo, up to and including hi."""
    for lo, hi in ISO286_STEPS:
        if lo < d_mm <= hi:
            return (lo, hi)
    raise ValueError(f"no ISO 286 step for a diameter of {d_mm} mm")


def pin_limits_mm(d: float) -> tuple[float, float]:
    """(smallest, largest) diameter of an m6 pin of nominal diameter d (mm)."""
    lo, hi = PIN_M6[iso286_step(d)]
    return d + lo / 1000, d + hi / 1000


def hole_limits_mm(d: float, hole_class: str) -> tuple[float, float]:
    """(smallest, largest) diameter of a hole of nominal diameter d reamed to hole_class (mm)."""
    lo, hi = HOLE_LIMITS[hole_class][iso286_step(d)]
    return d + lo / 1000, d + hi / 1000


def pin_length_tolerance(length_mm: float) -> float:
    """± mm of a dowel pin of that nominal length."""
    for longest, tol in PIN_LENGTH_TOLERANCE:
        if length_mm <= longest:
            return tol
    return PIN_LENGTH_TOLERANCE[-1][1]


def pin_key(key) -> int:
    """A pin diameter from the command line or a part key: 6, "6" or "6.0"."""
    try:
        d = float(key)
    except (TypeError, ValueError):
        d = None
    if d is None or d not in PINS:
        raise ValueError(f"unknown pin diameter {key!r}; expected one of {', '.join(map(str, PIN_DIAMETERS))}")
    return int(d)


# The pegs and holes of the NIST Assembly Task Board 1, at the sizes NVIDIA's Factory and IndustReal
# simulate them (their asset tables, docs/sources.md), in mm. A round peg is a ground g6 rod (both
# ends of Factory's tolerance are g6's limits), chamfered C0.5 at both ends (Misumi RGOCG); a
# rectangular peg is parallel key steel, width b in h9 and thickness h in h11 (h9 for the square
# 4 x 4), its long edges chamfered by `c` (the JIS B 1301 key table; Factory's loose pegs are
# these classes' lower limits), its ends square, as cut. Each hole has one size (Factory's), blind,
# DEPTH deep in a block of SIDE x SIDE x HEIGHT (IndustReal's insert).
PEG_SIZES = (4, 8, 12, 16)
PEG_SHAPES = ("round", "rect")
ROUND_PEGS = {4: dict(hole=4.1), 8: dict(hole=8.1), 12: dict(hole=12.2), 16: dict(hole=16.5)}
RECT_PEGS = {
    4: dict(b=4, h=4, b_tol=0.030, h_tol=0.030, c=(0.16, 0.25), hole=(4.11, 4.11)),
    8: dict(b=8, h=7, b_tol=0.036, h_tol=0.090, c=(0.25, 0.40), hole=(8.1444, 7.1340)),
    12: dict(b=12, h=8, b_tol=0.043, h_tol=0.090, c=(0.40, 0.60), hole=(12.1778, 8.1374)),
    16: dict(b=16, h=10, b_tol=0.043, h_tol=0.090, c=(0.40, 0.60), hole=(16.2182, 10.1576)),
}
PEG_G6 = {(3, 6): (-12, -4), (6, 10): (-14, -5), (10, 18): (-17, -6)}  # ISO 286 g6, µm
PEG_LENGTH = 50.0
ROUND_PEG_LENGTH_TOL = 0.3  # ± (Misumi RGOCG, 31 to 120 mm)
RECT_PEG_LENGTH_TOL = (-0.25, 0.0)  # (Misumi parallel keys, 31 to 50 mm)
ROUND_PEG_CHAMFER = 0.5
PEG_HOLE_SIDE, PEG_HOLE_HEIGHT, PEG_HOLE_DEPTH = 40.0, 28.0, 23.0


def peg_key(key) -> tuple[str, int]:
    """A peg's shape and size from a part key: "round_8", "rect_12"."""
    shape, _, size = str(key).partition("_")
    try:
        d = int(float(size))
    except ValueError:
        d = None
    if shape not in PEG_SHAPES or d not in PEG_SIZES:
        keys = ", ".join(f"{s}_{d}" for s in PEG_SHAPES for d in PEG_SIZES)
        raise ValueError(f"unknown peg {key!r}; expected one of {keys}")
    return shape, d


def round_peg_limits_mm(d: int) -> tuple[float, float]:
    """(smallest, largest) diameter of a round peg (g6, mm)."""
    lo, hi = PEG_G6[iso286_step(d)]
    return d + lo / 1000, d + hi / 1000


def peg_hole_mm(key) -> tuple[float, float]:
    """The hole of a peg (mm): (diameter, diameter) for a round one, (width, thickness) otherwise."""
    shape, d = peg_key(key)
    if shape == "round":
        return ROUND_PEGS[d]["hole"], ROUND_PEGS[d]["hole"]
    return RECT_PEGS[d]["hole"]


# Battery cells. kind: 'cradle' (cylindrical cell in a cradle with a coil spring), 'nine_volt'
# (PP3 block, keyed terminal block), 'coin' (coin and button cells under a hinged leaf-spring clip).
# Lengths in mm (L includes the + button), mass in g, F the contact force when seated (N),
# pre the spring compression when seated (mm).
CELLS = {
    "AAA": dict(kind="cradle", iec="LR03", volts=1.5, d=10.5, L=44.5, nub_d=3.8, nub_h=0.8, mass=11.5, F=2.5, pre=4.0),
    "AA": dict(kind="cradle", iec="LR6", volts=1.5, d=14.5, L=50.5, nub_d=5.5, nub_h=1.0, mass=23.0, F=3.5, pre=5.0),
    "C": dict(kind="cradle", iec="LR14", volts=1.5, d=26.2, L=50.0, nub_d=7.5, nub_h=1.5, mass=66.2, F=5.0, pre=5.0),
    "D": dict(kind="cradle", iec="LR20", volts=1.5, d=34.2, L=61.5, nub_d=9.5, nub_h=1.5, mass=139.0, F=6.0, pre=6.0),
    "CR123A": dict(
        kind="cradle", iec="CR17345", volts=3.0, d=17.0, L=34.5, nub_d=5.0, nub_h=1.0, mass=16.5, F=3.0, pre=4.0
    ),
    "18650": dict(
        kind="cradle", iec="INR18650", volts=3.6, d=18.4, L=65.0, nub_d=8.0, nub_h=0.5, mass=43.8, F=5.0, pre=5.0
    ),
    "21700": dict(
        kind="cradle", iec="INR21700", volts=3.6, d=21.22, L=70.3, nub_d=8.5, nub_h=0.5, mass=66.8, F=6.0, pre=5.0
    ),
    "9V": dict(kind="nine_volt", iec="6LR61", volts=9.0, W=26.5, T=17.5, L=48.5, mass=45.6, F=4.0, pre=5.0),
    "CR2032": dict(kind="coin", iec="CR2032", volts=3.0, d=20.0, h=3.2, mass=3.0, F=3.0),
    "LR44": dict(kind="coin", iec="LR44", volts=1.5, d=11.6, h=5.4, mass=1.9, F=2.0),
}
# the datasheets' minima (mm): every nominal size above is the datasheet's maximum
CELL_MIN = {
    "AAA": dict(d_min=9.5, L_min=43.3),
    "AA": dict(d_min=13.5, L_min=49.5),
    "C": dict(d_min=24.9, L_min=48.5),
    "D": dict(d_min=32.3, L_min=59.5),
    "CR123A": dict(d_min=16.0, L_min=33.5),
    "18650": dict(d_min=18.26, L_min=64.7),
    "21700": dict(d_min=21.0, L_min=69.95),
    "9V": dict(L_min=46.4, W_min=24.5, T_min=15.5),
    "CR2032": dict(d_min=19.7, h_min=2.9),
    "LR44": dict(d_min=11.3, h_min=5.0),
}
FORMATS = list(CELLS)


def wrapper_span(c: dict) -> tuple[float, float, float]:
    """Where a cylindrical cell's printed wrapper lies (mm): from x0 to x1 along the cell (- end at
    -L/2), at radius r. The cell's mesh and its label texture both take it from here, so the label
    is drawn at the wrapper's own proportions."""
    L, r, nh = c["L"], c["d"] / 2, c["nub_h"]
    return -L / 2 + 0.8, L / 2 - nh - 2.0, r + 0.02


def label_9v_size(c: dict) -> tuple[float, float]:
    """The 9V block's printed label (mm): its length along the block and its height."""
    return 0.7 * c["L"], c["T"] - 4.0


KINDS = ("screw", "bolt", "cap_screw", "nut", "washer", "cell", "holder", "pin", "pin_block", "peg", "peg_hole")
# a dowel pin (ISO 8734) and the block it goes into
DOWELS = ("pin", "pin_block")
# a peg of the NIST task board and its hole
PEGS = ("peg", "peg_hole")
# the fasteners with an external thread: an ISO 4017 screw (threaded to the head), an ISO 4014 bolt,
# an ISO 4762 socket head cap screw
THREADED = ("screw", "bolt", "cap_screw")
FASTENERS = ("screw", "bolt", "cap_screw", "nut", "washer")
# related elements that `--with` can add to a generated part
RELATED = {
    "screw": ("nut", "washer"),
    "bolt": ("nut", "washer"),
    "cap_screw": ("nut", "washer"),
    "nut": ("screw", "bolt", "cap_screw", "washer"),
    "washer": ("screw", "bolt", "cap_screw", "nut"),
    "cell": ("holder",),
    "holder": ("cell",),
    "pin": ("pin_block",),
    "pin_block": ("pin",),
    "peg": ("peg_hole",),
    "peg_hole": ("peg",),
}


def screw_name(size: str, length: float) -> str:
    return f"ISO4017_{size}x{length:g}"


def bolt_name(size: str, length: float) -> str:
    return f"ISO4014_{size}x{length:g}"


def cap_screw_name(size: str, length: float) -> str:
    return f"ISO4762_{size}x{length:g}"


def nut_name(size: str) -> str:
    return f"ISO4032_{size}"


def washer_name(size: str) -> str:
    return f"ISO7089_{size}"


def pin_name(d, length: float) -> str:
    return f"ISO8734_{pin_key(d)}x{length:g}"


def pin_block_name(d, hole_class: str = DEFAULT_HOLE_CLASS) -> str:
    return f"PinBlock_{pin_key(d)}{hole_class}"


def peg_name(key) -> str:
    shape, d = peg_key(key)
    return f"NIST_{shape}_peg_{d}"


def peg_hole_name(key) -> str:
    shape, d = peg_key(key)
    return f"NIST_{shape}_hole_{d}"


def asset_name(kind: str, size_or_format: str, length: float | None = None, hole_class: str | None = None) -> str:
    if kind == "screw":
        return screw_name(size_or_format, length or DEFAULT_LENGTH[size_or_format])
    if kind == "bolt":
        return bolt_name(size_or_format, length or DEFAULT_BOLT_LENGTH[size_or_format])
    if kind == "cap_screw":
        return cap_screw_name(size_or_format, length or DEFAULT_LENGTH[size_or_format])
    if kind == "nut":
        return nut_name(size_or_format)
    if kind == "washer":
        return washer_name(size_or_format)
    if kind == "cell":
        return f"Cell_{size_or_format}"
    if kind == "holder":
        return f"Holder_{size_or_format}"
    if kind == "pin":
        return pin_name(size_or_format, length or DEFAULT_PIN_LENGTH[pin_key(size_or_format)])
    if kind == "pin_block":
        return pin_block_name(size_or_format, hole_class or DEFAULT_HOLE_CLASS)
    if kind == "peg":
        return peg_name(size_or_format)
    if kind == "peg_hole":
        return peg_hole_name(size_or_format)
    raise ValueError(f"unknown kind {kind!r}, expected one of {KINDS}")
