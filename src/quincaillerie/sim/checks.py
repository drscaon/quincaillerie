"""Physics checks of generated assets in MuJoCo, read back from the OpenUSD files.

Every check builds a small OpenUSD scene (the assets referenced, a floor collider at z = 0, gravity),
saved under ``<set>/sim_test/scenes/`` so the same scenes can be opened in Blender or Isaac Sim, then
converts it to MuJoCo with ``mujoco_model.convert`` and simulates it on CPU.

* drop: each part dropped, tilted, from 4-5 cm. Passes when it rests on the floor: lowest point
  within 0.35 mm of it, vertical speed below 1 mm/s, or below a fifth of its speed when it keeps
  rolling (round cells, cap screws, whose thread's crests lift them a little as they pass).
* nut_on_screw: a nut threaded on its screw, both dropped. The nut must stay on its thread: axial
  shift below half a pitch (no thread skipped), off-axis below 0.3 mm.
* holder: an empty holder placed on the floor settles (below 0.3 mm) and its spring plate or clip
  stays at rest relative to it, in its frame (drift below 0.05 mm).
* seated: a cell seated in its holder, on the floor, the spring pushed back as designed. Relative to the
  holder, the cell stays within the holder's side play (+0.6 mm); the spring plate closes the play a cell
  shorter than its holder leaves, and stays on the cell (0.1 mm); a coin cell's clip stays put (0.3 mm).
* insertion: a cell put into its holder by a hand that pushes with at most three times the holder's
  contact force, then released: seated, spring compressed as designed, contact force within 10 % of
  the design; reversed: seated with the wrong polarity, or refused by the keying (9V).
* pin_in_block: a dowel pin held 0.5 mm above its block's hole, aligned, then released. With
  clearance (zero or more, from the drawn pin and hole) it drops through to the floor, upright;
  with interference it stops at the hole's entry, past its chamfer by at most a quarter of the
  block's thickness (a rigid body cannot be pressed in).
* peg_in_hole: a NIST peg held 0.5 mm above its block's blind hole, aligned, then released: it drops
  to the hole's floor (within 0.35 mm), upright (tilt below 2 degrees), centred (0.5 mm). A
  rectangular peg also keeps its yaw within the hole's play; turned by 10 degrees, it cannot enter
  and rests on the block's top.
* screwing (optional, slow): a nut turned on a fixed screw advances one pitch per turn within 5 %.
"""

from __future__ import annotations

import glob
import json
import os
import re
import time

import numpy as np
from pxr import Usd, UsdGeom, UsdPhysics

from ..batteries import FLOOR_T, holder_design, insertion_keys, key_pose
from ..catalog import CELLS, METRIC
from ..contract import is_engine_layer
from ..scenes import (
    add_ref,
    centre_height,
    drop_pose,
    new_scene,
    origin_for,
    plain_length,
    save,
    seated_overrides,
    under_head,
)
from ..usd import place, q2m, qmul, quat_axis_angle
from .mujoco_model import convert, scene

MM = 1e-3
OPTIONS = '<option timestep="{dt}" integrator="implicitfast" cone="elliptic"/>'
DEFAULT = '<default><geom solref="{tc} 1" solimp="0.95 0.99 0.0002" condim="4"/></default>'


# ------------------------------------------------------------------ the assets of a generated set
def inventory(set_dir):
    """{name: dict(kind, key, file, defect, ...)} for every asset under set_dir/assets, in name order."""
    out = {}
    for f in sorted(glob.glob(os.path.join(set_dir, "assets", "*.usd*"))):
        if is_engine_layer(f):  # an engine layer of an asset, not an asset
            continue
        st = Usd.Stage.Open(f)
        root = st.GetDefaultPrim()

        def get(a, r=root):
            # the drawn values are in the suite's namespace (Primvaria contract)
            attr = r.GetAttribute(f"primvaria:{a}" if a.startswith("variation:") else f"quincaillerie:{a}")
            return attr.Get() if attr else None

        out[root.GetName()] = dict(
            kind=get("category"),
            key=get("size") or get("format"),
            file=os.path.abspath(f),
            length=get("length"),
            defect=get("variation:defect") or "none",
            threaded=(get("collision") or "thread") == "thread",
            contact_force=get("contactForce"),
            preload=get("springPreload"),
            attrs={
                a.GetName().split(":", 1)[1]: a.Get()
                for a in root.GetAttributes()
                if a.GetName().startswith(("quincaillerie:", "primvaria:variation:"))
            },
        )
    return out


def _sound(items):
    return [(n, a) for n, a in items if a["defect"] == "none"]


def _threaded(items):
    """The fasteners whose collision carries the thread (collider "thread", not "simple")."""
    return [(n, a) for n, a in items if a["threaded"]]


# ------------------------------------------------------------------ test scenes
PIN_PAIRS = 8  # pin-in-block scenes per diameter, at most
PEG_PAIRS = 4  # peg-in-hole scenes per peg, at most
PEG_TURNED_DEG = 10.0  # the yaw of a rectangular peg that cannot enter its hole


def build_test_scenes(set_dir, pairs=2):
    """Write the gravity test scenes of a set; returns [(name, kind, path, info)].

    Every part is dropped; up to `pairs` nut-on-screw pairs per size (instances without defects:
    a damaged thread is tested by the jam check); every holder; every sound cell seated in a holder."""
    inv = inventory(set_dir)
    sdir = os.path.join(set_dir, "sim_test", "scenes")
    os.makedirs(sdir, exist_ok=True)
    out = []

    def new(name):
        return new_scene(os.path.join(sdir, f"{name}.usda"), floor_size=1.0)

    for name, a in inv.items():
        h = 0.05 if a["kind"] == "cell" else 0.04
        if a["kind"] == "holder":
            continue
        st = new(f"drop_{name}")
        pos, q = drop_pose(a["kind"], a["key"], h)
        add_ref(st, "part", a["file"], pos, q)
        out.append((f"drop_{name}", "drop", save(st), dict(part=name)))
    sizes = sorted({a["key"] for a in inv.values() if a["kind"] == "screw"}, key=lambda s: METRIC[s]["d"])
    for size in sizes:
        screws = _sound([(n, a) for n, a in inv.items() if a["kind"] == "screw" and a["key"] == size])
        nuts = _sound([(n, a) for n, a in inv.items() if a["kind"] == "nut" and a["key"] == size])
        # a nut holds on a screw by their threads: not with simple colliders
        screws, nuts = _threaded(screws), _threaded(nuts)
        for j, ((sn, sa), (nn, na)) in enumerate(zip(screws, nuts, strict=False)):
            if j >= pairs:
                break
            t = METRIC[size]
            P, L = t["P"] * MM, sa["length"]
            turns = max(2, int(round(0.4 * L / P)))
            # on a bolt (ISO 4014) the thread starts above the plain shank, at Lp, which is not a
            # whole number of pitches: the nut goes a whole number of turns above Lp, so that its
            # thread meets the bolt's in phase (off phase, the threads overlap and the parts fly)
            Lp = plain_length(sa["file"])
            z = Lp + max(1, turns - int(np.ceil(Lp / P - 1e-9))) * P
            head = under_head(sa["file"])  # the screw stands on its head, 2 cm up
            tag = f"nut_on_screw_{size}" + (f"_{j}" if len(screws) > 1 else "")
            st = new(tag)
            add_ref(st, "screw", sa["file"], (0, 0, 0.02))
            add_ref(st, "nut", na["file"], (0, 0, 0.02 + head + z))
            info = dict(size=size, z_nut=head + z, pitch=P, screw=sn, nut=nn)  # in the screw's frame
            out.append((tag, "nut_on_screw", save(st), info))
    for d in sorted({a["key"] for a in inv.values() if a["kind"] == "pin"}, key=float):
        pins = [(n, a) for n, a in inv.items() if a["kind"] == "pin" and a["key"] == d]
        blocks = [(n, a) for n, a in inv.items() if a["kind"] == "pin_block" and a["key"] == d]
        # every pin with every block of its diameter (at most PIN_PAIRS): both outcomes, in and refused
        for (pn, pa), (bn, ba) in [(p, b) for p in pins for b in blocks][:PIN_PAIRS]:
            tag = f"pin_in_block_{pn}_{bn.removeprefix('PinBlock_')}"
            st = new(tag)
            T = ba["attrs"]["thickness"]
            add_ref(st, "block", ba["file"], (0, 0, 0))
            add_ref(st, "pin", pa["file"], (0, 0, T + 0.5 * MM))  # chamfer 0.5 mm above the hole's entry
            info = dict(
                pin=pn,
                block=bn,
                thickness=T,
                chamfer=pa["attrs"]["chamfer"],
                clearance=(ba["attrs"]["holeDiameter"] - pa["attrs"]["diameter"]) / 2,
            )
            out.append((tag, "pin_in_block", save(st), info))
    pegs = sorted({(a["attrs"]["shape"], a["key"]) for a in inv.values() if a["kind"] == "peg"})
    for shape, d in pegs:
        ps = [(n, a) for n, a in inv.items() if a["kind"] == "peg" and (a["attrs"]["shape"], a["key"]) == (shape, d)]
        hs = [
            (n, a) for n, a in inv.items() if a["kind"] == "peg_hole" and (a["attrs"]["shape"], a["key"]) == (shape, d)
        ]
        pairs = [(p, h, 0.0) for p in ps for h in hs][:PEG_PAIRS]
        if shape == "rect" and pairs:  # turned, it does not fit
            pairs.append((pairs[0][0], pairs[0][1], PEG_TURNED_DEG))
        for (pn, pa), (hn, ha), yaw in pairs:
            tag = f"peg_in_hole_{pn}_{hn.removeprefix('NIST_')}" + (f"_turned{yaw:g}" if yaw else "")
            st = new(tag)
            H = ha["attrs"]["height"]
            add_ref(st, "block", ha["file"], (0, 0, 0))
            q = quat_axis_angle((0, 0, 1), np.radians(yaw))
            add_ref(st, "peg", pa["file"], (0, 0, H + 0.5 * MM), q)  # 0.5 mm above the hole's entry
            info = dict(peg=pn, block=hn, shape=shape, height=H, floor=H - ha["attrs"]["holeDepth"], yaw=yaw)
            if shape == "round":
                info["clearance"] = (ha["attrs"]["holeDiameter"] - pa["attrs"]["diameter"]) / 2
            else:
                gw = ha["attrs"]["holeWidth"] - pa["attrs"]["width"]
                gt = ha["attrs"]["holeThickness"] - pa["attrs"]["thickness"]
                info["clearance"] = min(gw, gt) / 2
                # the yaw the hole lets a centred peg take: its corner reaches the wall first
                info["play_deg"] = float(np.degrees(min(gw / pa["attrs"]["thickness"], gt / pa["attrs"]["width"])))
            out.append((tag, "peg_in_hole", save(st), info))
    for fmt in CELLS:
        holders = [(n, a) for n, a in inv.items() if a["kind"] == "holder" and a["key"] == fmt]
        # sound cells: a dent or a corrosion crust is in the colliders and changes how a cell seats
        # (tests/test_physical_defects.py), as a crushed thread changes how a nut turns
        cells = _sound([(n, a) for n, a in inv.items() if a["kind"] == "cell" and a["key"] == fmt])
        for hn, ha in holders:
            tag = f"holder_{hn.removeprefix('Holder_')}"
            st = new(tag)
            add_ref(st, "holder", ha["file"], (0, 0, 0))
            out.append((tag, "holder", save(st), dict(format=fmt, holder=hn)))
        for (hn, ha), (cn, ca) in zip(holders, cells, strict=False):
            tag = f"seated_{hn.removeprefix('Holder_')}"
            st = new(tag)
            add_ref(st, "holder", ha["file"], (0, 0, 0))
            cpos, cq, movers = seated_overrides(fmt)
            add_ref(st, "cell", ca["file"], cpos, cq)
            for mname, (p, q) in movers.items():
                place(st.OverridePrim(f"/World/holder/{mname}"), p, q)
            play = ha["attrs"].get("variation:play_dmm", 0.0) or 0.0
            side = (0.3 + play / 2) if CELLS[fmt]["kind"] == "coin" else (1.5 + play)
            info = dict(format=fmt, mover=mname, holder=hn, cell=cn, side_play=side)
            out.append((tag, "seated", save(st), info))
    return out


def body_points(stage):
    """Collision sample points of every rigid body, in the body frame: {body name: (N, 3)}."""
    cache = UsdGeom.XformCache()
    out = {}
    for b in [p for p in stage.Traverse() if p.HasAPI(UsdPhysics.RigidBodyAPI)]:
        Mb_inv = cache.GetLocalToWorldTransform(b).GetInverse()
        pts = []
        for p in Usd.PrimRange(b):
            if p != b and p.HasAPI(UsdPhysics.RigidBodyAPI):
                continue
            if not p.HasAPI(UsdPhysics.CollisionAPI):
                continue
            M = np.array(cache.GetLocalToWorldTransform(p) * Mb_inv)
            if p.IsA(UsdGeom.Mesh):
                P = np.array(UsdGeom.Mesh(p).GetPointsAttr().Get(), float)
            elif p.IsA(UsdGeom.Cube):
                s = UsdGeom.Cube(p).GetSizeAttr().Get() / 2
                P = np.array([[x, y, z] for x in (-s, s) for y in (-s, s) for z in (-s, s)])
            elif p.IsA(UsdGeom.Cylinder):
                c = UsdGeom.Cylinder(p)
                r, h = c.GetRadiusAttr().Get(), c.GetHeightAttr().Get() / 2
                t = np.linspace(0, 2 * np.pi, 64, endpoint=False)
                ring = np.c_[r * np.cos(t), r * np.sin(t)]
                ax = c.GetAxisAttr().Get()
                P = np.array(
                    [{"Z": (a, b2, zz), "X": (zz, a, b2), "Y": (a, zz, b2)}[ax] for zz in (-h, h) for a, b2 in ring]
                )
            else:
                continue
            pts.append((np.c_[P, np.ones(len(P))] @ M)[:, :3])
        if pts:
            out[b.GetName()] = np.vstack(pts)
    return out


def initial_positions(stage):
    cache = UsdGeom.XformCache()
    return {
        p.GetName(): np.array(cache.GetLocalToWorldTransform(p).ExtractTranslation())
        for p in stage.Traverse()
        if p.HasAPI(UsdPhysics.RigidBodyAPI)
    }


# ------------------------------------------------------------------ MuJoCo runs
def run_mujoco(path, seconds, dt):
    """Simulate a scene; contacts a little stiffer (time constant 10 steps, at least 1 ms)."""
    import mujoco

    st = Usd.Stage.Open(path)
    xml = convert(
        st, options=OPTIONS.format(dt=dt), default=DEFAULT.format(tc=max(0.001, 10 * dt) if dt < 5e-4 else 0.002)
    )
    m = mujoco.MjModel.from_xml_string(xml)
    d = mujoco.MjData(m)
    names = [m.body(i).name for i in range(1, m.nbody)]
    t0 = time.time()
    for _ in range(int(seconds / dt)):
        mujoco.mj_step(m, d)
    final = {n: (d.xpos[m.body(n).id].copy(), d.xquat[m.body(n).id].copy()) for n in names}
    vel = {n: d.cvel[m.body(n).id][3:].copy() for n in names}
    return dict(final=final, vel=vel, wall=time.time() - t0, finite=bool(np.isfinite(d.qpos).all()))


def check_scene(name, kind, path, info):
    st = Usd.Stage.Open(path)
    pts = body_points(st)
    init = initial_positions(st)
    fast = kind == "nut_on_screw" or (kind == "drop" and info["part"].startswith("ISO"))
    dt = 1e-4 if fast else 5e-4
    T = {"drop": 1.5, "nut_on_screw": 1.0, "holder": 1.0, "seated": 1.0, "pin_in_block": 1.0, "peg_in_hole": 1.0}[kind]
    if kind == "drop" and fast:
        T = 1.2
    r = run_mujoco(path, T, dt)
    if not r["finite"]:
        return False, "diverged", r["wall"]
    if kind == "drop":
        pos, quat = r["final"]["part"]
        low = ((pts["part"] @ q2m(quat).T) + pos)[:, 2].min() / MM
        vz = abs(r["vel"]["part"][2]) / MM
        v = np.linalg.norm(r["vel"]["part"]) / MM
        # a part that rolls on round surfaces (a cell, a cap screw on its head and thread) keeps
        # some vertical speed as its thread's crests pass under it: small against its rolling
        ok = abs(low) < 0.35 and (vz < 1.0 or (v > 5 and vz < 0.2 * v))
        msg = f"lowest point {low:+.3f} mm, vertical speed {vz:.2f} mm/s" + (
            f", rolling at {v:.0f} mm/s" if v > 5 else ""
        )
        return ok, msg, r["wall"]
    if kind == "nut_on_screw":
        pb, qb = r["final"]["screw"]
        pn, _ = r["final"]["nut"]
        rel = q2m(qb).T @ (pn - pb)
        dz = rel[2] / MM - info["z_nut"] / MM
        off = np.hypot(*rel[:2]) / MM
        low = ((pts["screw"] @ q2m(qb).T) + pb)[:, 2].min() / MM
        ok = abs(dz) < 0.5 * info["pitch"] / MM and off < 0.3 and abs(low) < 0.35  # no thread skipped
        return (
            ok,
            f"nut moved {dz:+.3f} mm along the screw, off-axis {off:.3f} mm; screw lowest point {low:+.2f} mm",
            r["wall"],
        )
    if kind == "pin_in_block":
        # with clearance (even none) the pin drops through the hole to the floor; with interference
        # it stops on its chamfer at the hole's entry: a rigid body cannot be pressed in
        pp, qp = r["final"]["pin"]
        pb, _ = r["final"]["block"]
        low = ((pts["pin"] @ q2m(qp).T) + pp)[:, 2].min() / MM
        tilt = np.degrees(np.arccos(np.clip(q2m(qp)[2, 2], -1, 1)))
        off = np.hypot(*(pp - pb)[:2]) / MM
        T, c, gap = info["thickness"] / MM, info["chamfer"] / MM, info["clearance"] / MM * 1000
        if gap >= 0:
            ok = abs(low) < 0.35 and tilt < 2.0
            msg = f"clearance {gap:+.1f} µm: pin went in, its end {low:+.3f} mm from the floor, tilt {tilt:.2f}°"
        else:
            # it stops at the entry: past its chamfer only by what the soft contacts let through
            ok = T - c - 0.25 * T < low < T + 0.05 and tilt < 2.0
            msg = f"interference {gap:+.1f} µm: pin stopped {T - low:.3f} mm into the hole (chamfer {c:g} mm)"
        return ok and off < 0.5, msg, r["wall"]
    if kind == "peg_in_hole":
        pp, qp = r["final"]["peg"]
        pb, qb = r["final"]["block"]
        low = ((pts["peg"] @ q2m(qp).T) + pp)[:, 2].min() / MM
        R = q2m(qb).T @ q2m(qp)  # the peg in the block's frame
        tilt = np.degrees(np.arccos(np.clip(R[2, 2], -1, 1)))
        yaw = np.degrees(np.arctan2(R[1, 0], R[0, 0]))
        off = np.hypot(*(pp - pb)[:2]) / MM
        H, F, gap = info["height"] / MM, info["floor"] / MM, info["clearance"] / MM * 1000
        if info["yaw"]:
            ok = abs(low - H) < 0.35 and tilt < 2.0
            msg = f"turned {info['yaw']:g}°: peg stayed on the block's top, its end {low - H:+.3f} mm from it"
            return ok, msg, r["wall"]
        ok = abs(low - F) < 0.35 and tilt < 2.0 and off < 0.5
        msg = f"clearance {gap:.0f} µm: peg went in, its end {low - F:+.3f} mm from the hole's floor, tilt {tilt:.2f}°"
        if info["shape"] == "rect":
            ok = ok and abs(yaw) <= info["play_deg"] + 0.05
            msg += f", yaw {yaw:+.2f}° (play {info['play_deg']:.2f}°)"
        return ok, msg, r["wall"]
    if kind == "holder":
        mover = "spring_plate" if "spring_plate" in r["final"] else "clip"
        pb, qb = r["final"]["base"]
        mb = pb - init["base"]
        # the contact in the base's frame (the base starts unrotated)
        dp = np.linalg.norm(q2m(qb).T @ (r["final"][mover][0] - pb) - (init[mover] - init["base"])) / MM
        db = np.linalg.norm(mb) / MM
        return dp < 0.05 and db < 0.3, f"{mover} drift {dp:.4f} mm, base settled {db:.3f} mm", r["wall"]
    mover = info["mover"]
    pb, qb = r["final"]["base"]

    def moved(name):  # displacement relative to the holder's base (which starts unrotated)
        return np.linalg.norm(q2m(qb).T @ (r["final"][name][0] - pb) - (init[name] - init["base"])) / MM

    def ends(name):  # how far a body reaches along the holder
        p, q = r["final"][name]
        x = (((pts[name] @ q2m(q).T) + p - pb) @ q2m(qb))[:, 0] / MM
        return x.min(), x.max()

    dc, dm = moved("cell"), moved(mover)
    lim = info.get("side_play", 0.0) + 0.6
    msg = f"cell moved {dc:.3f} mm in its holder (play {lim:.1f}), {mover} moved {dm:.3f} mm"
    if mover == "clip":
        return dc < lim and dm < 0.3, msg, r["wall"]
    gap = ends("cell")[0] - ends(mover)[1]
    return dc < lim and abs(gap) < 0.1, f"{msg}, {gap:+.3f} mm from the cell", r["wall"]


def settle_scene(path, seconds=1.0, dt=5e-4):
    """The whole scene of a set under gravity: every body must come to rest on the floor.

    Meant for sets made with simple colliders (hundreds of fasteners in one scene); with threaded
    colliders the model has about a thousand collision pieces per screw."""
    r = run_mujoco(path, seconds, dt)
    n = len(r["final"])
    if not r["finite"]:
        return False, f"{n} bodies, diverged", r["wall"]
    speed = max(np.linalg.norm(v) for v in r["vel"].values()) / MM
    low = min(p[2] for p, _ in r["final"].values()) / MM
    ok = speed < 10.0 and low > -1.0
    return ok, f"{n} bodies at rest: fastest {speed:.2f} mm/s, lowest centre {low:+.2f} mm", r["wall"]


# ------------------------------------------------------------------ insertion
HAND = '<body name="hand" mocap="true" pos="{pos}" quat="{quat}"><site name="grip_hand"/></body>'
HAND_FORCE = 3.0  # the hand pushes with at most this many times the holder's contact force
HAND_GIVE = 0.5  # mm: how far the cell is from where the hand wants it when the hand reaches that force


def grip(fmt: str) -> str:
    """The hand's hold on a cell (MJCF): six servos pull the cell's centre (a site, from grip_site)
    towards the hand, with a bounded force along each axis and a bounded torque about each. Not a
    weld: a cell that its holder stops stays out, instead of being forced in."""
    D, c = holder_design(fmt), CELLS[fmt]
    size, mass = (D["L"] if D["axis"] == "x" else c["d"]) * MM, c["mass"] * 1e-3
    force = HAND_FORCE * c["F"]
    torque = force * size / 4  # two fingers, half a cell apart
    servos = []
    for kind, most, give, inertia in (
        ("push", force, HAND_GIVE * MM, mass),
        ("turn", torque, HAND_GIVE * MM / (size / 2), mass * size**2 / 12),
    ):
        k = most / give
        for axis in range(3):
            gear = ["0"] * 6
            gear[axis + (3 if kind == "turn" else 0)] = "1"
            servos.append(
                f'<position name="{kind}_{"xyz"[axis]}" site="grip_cell" refsite="grip_hand" gear="{" ".join(gear)}" '
                f'kp="{k:.6g}" kv="{2 * (k * inertia) ** 0.5:.6g}" forcerange="{-most:.6g} {most:.6g}"/>'
            )
    return f"<actuator>{''.join(servos)}</actuator>"


def let_go(m):
    """The hand opens: its servos stop acting."""
    m.opt.disableactuator = 1  # group 0, the only one


def grip_site(xml: str, lift: float, body: str = "cell") -> str:
    """The MJCF with a site at the centre of ``body``, ``lift`` above its origin, for the hand."""
    return re.sub(rf'(<body name="{body}"[^>]*>)', rf'\g<1><site name="grip_cell" pos="0 0 {lift:.9g}"/>', xml, count=1)


TAU = 0.002  # N.m for an M8 (scaled with d^3): turns a sound nut, not a crushed thread
REV = {"cradle": (0, 0, 0, 1.0), "nine_volt": (0, 1.0, 0, 0), "coin": (0, 1.0, 0, 0)}  # 180 deg about z, x, x


SETTLE_WINDOW = 0.2  # s: an inserted cell must have stayed (mean speed below 1 mm/s) over the last 0.2 s


def insertion(cell_file, holder_file, fmt, reverse=False, record=False):
    """A hand of bounded force carries the cell along the scripted keys, then lets go.

    The design values (contact force, spring compression) are read from the holder's file, so a
    varied holder (tired spring, softer clip) is checked against what it was made to do."""
    import mujoco

    hstage = Usd.Stage.Open(holder_file)  # kept alive while its prims are read
    hroot = hstage.GetDefaultPrim()
    force_design = hroot.GetAttribute("quincaillerie:contactForce").Get()
    pre_attr = hroot.GetAttribute("quincaillerie:springPreload")
    pre_design = pre_attr.Get() / MM if pre_attr else None
    # a cell made shorter than nominal (within its tolerance) compresses the spring, or lifts the
    # clip, less: what this holder should do with this cell
    cstage = Usd.Stage.Open(cell_file)
    dl = cstage.GetDefaultPrim().GetAttribute("primvaria:variation:length_dmm")
    dl = dl.Get() if dl else 0.0
    Dn = holder_design(fmt)
    if pre_design is not None:
        k_attr = hroot.GetAttribute("quincaillerie:springStiffness").Get()
        pre_design = pre_design + dl
        force_design = k_attr * pre_design * MM
    else:
        force_design = force_design * (Dn["theta0"] + Dn["q_seat"] + dl / Dn["lever"]) / (Dn["theta0"] + Dn["q_seat"])

    D = holder_design(fmt)
    K = insertion_keys(fmt)
    q_rev = np.array(REV[D["kind"]]) if reverse else np.array([1.0, 0, 0, 0])
    keys = K["keys"]
    lift = centre_height(cell_file)  # the keys place the cell's centre; its file's origin is under it
    c0, q0 = key_pose(fmt, keys[0][1], keys[0][2])
    q0 = np.array(qmul(q0, q_rev))
    o0 = origin_for(c0, q0, lift)  # where the cell's file goes for its centre to be at c0
    holder = ("holder", holder_file, (0, 0, 0), (1, 0, 0, 0), {"kinematic": True})  # held in place
    st = scene(None, [holder, ("cell", cell_file, tuple(o0), tuple(q0), {})])
    xml = convert(
        st,
        # at 0.5 ms, a coin cell's edge caught on the corner of its clip, a leaf of 0.4 g, and one
        # insertion in 84 failed; at 0.1 ms, none in 564
        options=OPTIONS.format(dt=0.0001),
        default=DEFAULT.format(tc=0.002),
        extra_world=HAND.format(pos=" ".join(map(str, c0)), quat=" ".join(map(str, q0))),
        extra_xml=grip(fmt),
    )
    xml = grip_site(xml, lift)
    m = mujoco.MjModel.from_xml_string(xml)
    d = mujoco.MjData(m)
    cell = m.body("cell").id
    hand = m.body_mocapid[m.body("hand").id]
    qa = m.jnt_qposadr[m.body_jntadr[cell]]
    mujoco.mj_forward(m, d)
    frames = []
    push = 0.0  # the hand's greatest force along one of its axes
    t0 = time.time()

    def cell_centre():
        R = np.zeros(9)
        mujoco.mju_quat2Mat(R, d.qpos[qa + 3 : qa + 7])
        return d.qpos[qa : qa + 3] + R.reshape(3, 3) @ np.array([0, 0, lift])

    f6 = np.zeros(6)

    def add_contacts(touch):
        for i in range(d.ncon):
            con = d.contact[i]
            n1, n2 = m.geom(con.geom1).name, m.geom(con.geom2).name
            mujoco.mj_contactForce(m, d, i, f6)
            for x, y in ((n1, n2), (n2, n1)):
                touch.setdefault(x, {})
                touch[x][y] = touch[x].get(y, 0.0) + abs(f6[0])

    before = None  # the cell's centre SETTLE_WINDOW before the end
    window, n_window = {}, 0  # contact forces summed over the last SETTLE_WINDOW, and how many steps
    while d.time < K["T"]:
        if d.time >= K["T"] - SETTLE_WINDOW:
            if before is None:
                before = cell_centre()
            add_contacts(window)
            n_window += 1
        t = d.time
        if t < K["t_release"]:
            i = max(j for j in range(len(keys)) if keys[j][0] <= t)
            a, b = keys[i], keys[min(i + 1, len(keys) - 1)]
            u = 0 if b[0] == a[0] else np.clip((t - a[0]) / (b[0] - a[0]), 0, 1)
            u = 0.5 - 0.5 * np.cos(np.pi * u)
            cc, qq = key_pose(fmt, np.array(a[1]) + (np.array(b[1]) - np.array(a[1])) * u, a[2] + (b[2] - a[2]) * u)
            qq = qmul(qq, q_rev)
            d.mocap_pos[hand], d.mocap_quat[hand] = cc, qq
        else:
            let_go(m)
        mujoco.mj_step(m, d)
        push = max(push, float(np.abs(d.actuator_force[:3]).max()))
        if record and int(d.time / 0.05) != int((d.time - m.opt.timestep) / 0.05):
            frames.append(dict(t=float(d.time), qpos=d.qpos.tolist()))
    # contact forces: their mean over the last SETTLE_WINDOW, as the speed (they jitter step to step)
    touch = {name: {other: f / n_window for other, f in row.items()} for name, row in window.items()}
    R = np.zeros(9)
    mujoco.mju_quat2Mat(R, d.qpos[qa + 3 : qa + 7])
    R = R.reshape(3, 3)
    centre = (d.qpos[qa : qa + 3] + R @ np.array([0, 0, lift])) / MM
    centre[2] -= FLOOR_T
    # the mean speed over the last SETTLE_WINDOW: a cell held by a clip jitters from step to step
    # (0.2 to 1.4 mm/s with MuJoCo 4.1) while it stays where it is
    speed = np.linalg.norm(cell_centre() - before) / SETTLE_WINDOW / MM
    res = dict(
        format=fmt,
        reverse=reverse,
        centre_mm=centre.tolist(),
        speed_mm_s=float(speed),
        hand_N=push,
        hand_max_N=HAND_FORCE * CELLS[fmt]["F"],
        wall=time.time() - t0,
    )
    if D["kind"] in ("cradle", "nine_volt"):
        tilt = float(np.degrees(np.arcsin(min(1, abs(R[2, 0])))))
        comp = -d.qpos[m.jnt_qposadr[m.joint("spring").id]] / MM
        k = float(m.jnt_stiffness[m.joint("spring").id])
        # in the cradle: on the bed, or a cell thinner than nominal (down to its datasheet's minimum)
        # held by its two contacts a little above it, as they clamp it at the axis height they are made for
        low, high = lift / MM - 0.4, D["half_h"] + 1.0
        # and against the + contact: a cell shorter by dl has its centre dl / 2 further that way
        seated = abs(centre[0] + dl / 2) < 0.6 and low < centre[2] < high and tilt < 1.0 and speed < 1.0
        if D["kind"] == "cradle":
            on = touch.get("plus_plate", {})
            F = sum(on.values())
            pol = "correct" if set(on) == {"nub"} else ("reversed" if "can" in on else "no contact")
        else:
            F = sum(
                v
                for g, dct in touch.items()
                if g.startswith(("term_", "slot_"))
                for g2, v in dct.items()
                if g2 in ("can", "plus_snap", "minus_snap")
            )
            pol = "correct, keyed" if seated else "blocked by keying"
        res.update(
            tilt_deg=tilt,
            compression_mm=float(comp),
            design_mm=pre_design,
            stiffness=k,
            force_N=float(F) if seated else None,
            force_design_N=force_design,
            seated=bool(seated),
            polarity=pol,
        )
    else:
        tilt = float(np.degrees(np.arccos(min(1, abs(R[2, 2])))))
        q = d.qpos[m.jnt_qposadr[m.joint("clip").id]]
        on = {}
        for g in ("clip_plate", "clip_lead"):
            for g2, v in touch.get(g, {}).items():
                on[g2] = on.get(g2, 0.0) + v
        top = "can" if "can" in on else ("cap" if "cap" in on else "none")
        seated = (
            np.hypot(centre[0], centre[1]) < 0.6 and abs(centre[2] - lift / MM) < 0.15 and tilt < 1.0 and speed < 1.0
        )
        res.update(
            tilt_deg=tilt,
            clip_lift_deg=float(np.degrees(q)),
            force_N=float(sum(on.values())),
            force_design_N=force_design,
            seated=bool(seated),
            polarity={"can": "correct (+ under the clip)", "cap": "reversed (- under the clip)"}.get(top, "no contact"),
        )
    if record:
        res["frames"] = frames
        res["xml"] = xml
    return res


def check_insertion(res):
    """Normal insertion: seated, spring at its expected compression (+-0.1 mm), force within 10 % (clip:
    15 %) of what this holder (its drawn spring or clip) should give with this cell (its drawn length).
    Reversed: a 9V must be refused (keyed); other cells seat with the wrong polarity."""
    hand = f"hand {res['hand_N']:.1f} N at most"
    if res["reverse"]:
        if res["format"] == "9V":
            return not res["seated"], f"{res['polarity']}, {hand}"
        state = "seated" if res["seated"] else f"not seated ({res['speed_mm_s']:.2f} mm/s)"
        return res["seated"] and "reversed" in res["polarity"], f"{state}, {res['polarity']}, {hand}"
    ok = res["seated"] and res["polarity"].startswith("correct")
    if "compression_mm" in res:
        ok = ok and abs(res["compression_mm"] - res["design_mm"]) < 0.1
        msg = f"spring {res['compression_mm']:.2f}/{res['design_mm']:.2f} mm, F {res['force_N'] or 0:.2f} N"
    else:
        msg = f"clip lifted {res['clip_lift_deg']:.2f} deg, F {res['force_N']:.2f} N"
    # the clip force comes from an estimate of where the clip touches the cell: 15 % (springs: 10 %)
    tol = 0.10 if "compression_mm" in res else 0.15
    ok = ok and res["force_N"] is not None and abs(res["force_N"] - res["force_design_N"]) < tol * res["force_design_N"]
    return ok, f"{msg} (expected {res['force_design_N']:.2f} N), {res['polarity']}, {hand}"


# ------------------------------------------------------------------ screwing (optional)
def screwing(screw_file, nut_file, size, seconds=3.0):
    """A nut driven at 1 turn/s on a fixed screw, then backwards; advance per turn vs the pitch."""
    import mujoco

    P = METRIC[size]["P"] * MM
    st = scene(
        None,
        [
            ("bolt", screw_file, (0, 0, 0), (1, 0, 0, 0), {"kinematic": True}),
            ("nut", nut_file, (0, 0, under_head(screw_file) + 4 * P), (1, 0, 0, 0), {}),  # 4 pitches up
        ],
    )
    dt = 1e-4
    xml = convert(
        st,
        options=OPTIONS.format(dt=dt),
        default='<default><geom solref="0.0005 1" solimp="0.95 0.99 0.0001" margin="0" condim="4"/></default>',
    )
    m = mujoco.MjModel.from_xml_string(xml)
    d = mujoco.MjData(m)
    bid = m.body("nut").id
    mujoco.mj_forward(m, d)

    def yaw(q):
        w, x, y, z = q
        return np.arctan2(2 * (w * z + x * y), 1 - 2 * (y * y + z * z))

    out = []
    for omega, label in ((-2 * np.pi, "tighten"), (2 * np.pi, "loosen")):
        turned, prev, z0 = 0.0, yaw(d.qpos[3:7]), d.qpos[2]
        kd = m.body_inertia[bid][2] / (dt * 5)
        rows = []
        for i in range(int(seconds / dt)):
            d.xfrc_applied[bid] = [0, 0, 0, 0, 0, -kd * (d.qvel[5] - omega)]
            mujoco.mj_step(m, d)
            y = yaw(d.qpos[3:7])
            turned += (y - prev + np.pi) % (2 * np.pi) - np.pi
            prev = y
            if i % int(0.01 / dt) == 0:
                rows.append((turned / (2 * np.pi), (d.qpos[2] - z0) / MM))
        A = np.array(rows)
        sel = np.abs(A[:, 0]) >= 0.25
        per = float(np.polyfit(A[sel, 0], A[sel, 1], 1)[0])
        out.append(dict(label=label, turns=float(turned / (2 * np.pi)), per_turn_mm=per))
    return out


def nut_on_screw(screw_file, nut_file, zn, dt=1e-4):
    """The MuJoCo model of a nut held at height ``zn`` (m) of a fixed screw's file, without gravity,
    with contacts stiff enough for threads."""
    import mujoco

    st = scene(
        None,
        [
            ("bolt", screw_file, (0, 0, 0), (1, 0, 0, 0), {"kinematic": True}),
            ("nut", nut_file, (0, 0, zn), (1, 0, 0, 0), {}),
        ],
    )
    xml = convert(
        st,
        options=OPTIONS.format(dt=dt).replace('"/>', '" gravity="0 0 0"/>'),
        default='<default><geom solref="0.0005 1" solimp="0.95 0.99 0.0001" margin="0" condim="4"/></default>',
    )
    return mujoco.MjModel.from_xml_string(xml)


def _drive(screw_file, nut_file, size, zn, down, max_turns, rate):
    """A nut driven at `rate` turns/s with a torque limit, no gravity; returns its final height."""
    import mujoco

    m = nut_on_screw(screw_file, nut_file, zn)
    d, dt = mujoco.MjData(m), m.opt.timestep
    bid = m.body("nut").id
    va = m.jnt_dofadr[m.body_jntadr[bid]]
    omega = (-1 if down else 1) * 2 * np.pi * rate
    tau_max = TAU * (METRIC[size]["d"] / 8.0) ** 3  # N.m, a light hand on a nut driver
    kd = m.body_inertia[bid][2] / (dt * 5)
    for _ in range(int(max_turns / rate / dt)):
        tau = float(np.clip(-kd * (d.qvel[va + 5] - omega), -tau_max, tau_max))
        d.xfrc_applied[bid] = [0, 0, 0, 0, 0, tau]
        mujoco.mj_step(m, d)
    return float(d.qpos[m.jnt_qposadr[m.body_jntadr[bid]] + 2])


def _on_thread(screw, size, turns) -> float:
    """Height (m), in a screw's own file, of a nut ``turns`` whole pitches up its thread: the two
    threads are in phase there. The file counts from the top of the screw's head, and the thread
    starts under the head, or past a bolt's plain shank."""
    return under_head(screw["file"]) + plain_length(screw["file"]) + turns * METRIC[size]["P"] * MM


def beside_crush(screw, nut, size):
    """Where a nut starts beside the crushed part of a screw's thread, to be driven into it: (whole
    pitches up the thread, True to go down, towards the head). Above the damage if the whole nut fits
    between it and the tip, else below it, one pitch or more from the head, whose fillet would hold the
    nut, else above with its top past the tip and at least two pitches on the thread. None on a thread
    too short for any of these."""
    from ..fasteners import _zone
    from ..variation import FastenerVariation

    a = screw["attrs"]
    P, H = METRIC[size]["P"] * MM, nut["attrs"]["height"]
    v = FastenerVariation(defect_z=a["variation:defect_z"], defect_angle_deg=a["variation:defect_angle_deg"])
    thread = a["length"] - plain_length(screw["file"])
    z0, z1, _, _ = _zone(v, thread, P)  # along the thread, from where it starts
    above, below = int(np.ceil((z1 + 0.6 * P) / P)), int(np.floor((z0 - 0.6 * P - H) / P))
    if z1 + 1.6 * P + H <= thread or (below < 1 and (above + 2) * P <= thread):
        return above, True
    return (below, False) if below >= 1 else None


def jam(screw, nut, size, sound_screw, max_turns=3.0, rate=2.0):
    """A defect that must matter: a sound nut, driven with a light torque towards the crushed thread
    of a screw, stops at it; the same nut on a sound screw, from the same place, goes on.

    screw, nut, sound_screw: inventory entries, the two screws of one preset, long enough for
    ``beside_crush``. Returns dict(stopped, travel_mm, sound_travel_mm)."""
    turns, down = beside_crush(screw, nut, size)
    t0 = time.time()

    def travel(entry):  # each screw has its own drawn head, so its own height for the same place
        zn = _on_thread(entry, size, turns)
        return abs(_drive(entry["file"], nut["file"], size, zn, down, max_turns, rate) - zn) / MM

    crushed, sound = travel(screw), travel(sound_screw)
    return dict(
        stopped=bool(crushed < sound - 0.25 * METRIC[size]["P"]),  # held back by the crushed thread
        travel_mm=crushed,
        sound_travel_mm=sound,
        down=down,
        wall=time.time() - t0,
    )


def through(screw, nut, size, rate=2.0):
    """A sound nut driven with a light torque from the head of a screw to its tip, no gravity.

    screw, nut: inventory entries. Returns the distance travelled along the screw (mm). On a sound
    screw the nut runs the whole thread and stops turning usefully once it leaves the tip."""
    zn = _on_thread(screw, size, 2)
    thread = screw["attrs"]["length"] - plain_length(screw["file"])
    turns = (thread - nut["attrs"]["height"]) / (METRIC[size]["P"] * MM) - 2 + 1
    return abs(_drive(screw["file"], nut["file"], size, zn, False, turns, rate) - zn) / MM


# ------------------------------------------------------------------ the whole suite
def sim_test(set_dir, insertions=True, screw=False, verbose=True, only=None, defects=False, scene=False):
    rows = []

    def add(name, kind, ok, msg, wall):
        rows.append(dict(test=name, kind=kind, ok=bool(ok), info=msg, wall=round(wall, 2)))
        if verbose:
            print(f"{'PASS' if ok else 'FAIL'}  {name:28s} {msg}  ({wall:.1f}s)", flush=True)

    for name, kind, path, info in build_test_scenes(set_dir):
        if only and only not in name:
            continue
        ok, msg, wall = check_scene(name, kind, path, info)
        add(name, kind, ok, msg, wall)
    inv = inventory(set_dir)

    def of(kind, key, sound=False):
        items = [(n, a) for n, a in inv.items() if a["kind"] == kind and a["key"] == key]
        return _sound(items) if sound else items

    if insertions:
        for fmt in CELLS:
            for (hn, ha), (_, ca) in zip(of("holder", fmt), of("cell", fmt, sound=True), strict=False):
                tag = f"insertion_{hn.removeprefix('Holder_')}"
                if only and only not in tag:
                    continue
                for rev in (False, True):
                    r = insertion(ca["file"], ha["file"], fmt, rev)
                    ok, msg = check_insertion(r)
                    add(f"{tag}{'_reversed' if rev else ''}", "insertion", ok, msg, r["wall"])
    if scene and (not only or only in "scene"):
        ok, msg, wall = settle_scene(os.path.join(set_dir, "scene.usda"))
        add("scene", "scene", ok, msg, wall)
    if defects:
        for size in METRIC:
            nuts = _threaded(of("nut", size, sound=True))
            for sn, sa in _threaded(of("screw", size)):
                if sa["defect"] != "crushed_thread" or not nuts or (only and only not in f"jam_{sn}"):
                    continue
                # a sound screw of the same preset: a bolt's thread is not where a screw's is
                preset = sa["attrs"]["designation"]
                sound = [
                    item
                    for item in _threaded(of("screw", size, sound=True))
                    if item[1]["attrs"]["designation"] == preset
                ]
                if not sound:
                    continue
                if beside_crush(sa, nuts[0][1], size) is None:
                    if verbose:
                        print(f"SKIP  {f'jam_{sn}':28s} the thread is too short for a nut beside its crushed part")
                    continue
                r = jam(sa, nuts[0][1], size, sound[0][1])
                msg = (
                    f"nut driven {'down' if r['down'] else 'up'} with a light torque: {r['travel_mm']:.2f} mm, "
                    f"then stuck (on a sound screw: {r['sound_travel_mm']:.2f} mm)"
                )
                add(f"jam_{sn}", "jam", r["stopped"], msg, r["wall"])
    if screw:
        for size in METRIC:
            sc, nu = _threaded(of("screw", size, sound=True)), _threaded(of("nut", size, sound=True))
            # the nut starts 4 pitches under the head: a screw threaded to the head (ISO 4017), not a
            # bolt or cap screw whose plain shank is there
            sc = sorted(sc, key=lambda item: not item[0].startswith("ISO4017"))
            if sc and nu and (not only or only in f"screwing_{size}"):
                t0 = time.time()
                res = screwing(sc[0][1]["file"], nu[0][1]["file"], size)
                P = METRIC[size]["P"]
                ok = all(abs(abs(x["per_turn_mm"]) - P) <= 0.05 * P and abs(x["turns"]) > 1 for x in res)
                msg = ", ".join(f"{x['label']} {x['turns']:+.2f} turns, {x['per_turn_mm']:+.3f} mm/turn" for x in res)
                add(f"screwing_{size}", "screwing", ok, f"{msg} (pitch {P} mm)", time.time() - t0)
    os.makedirs(os.path.join(set_dir, "sim_test"), exist_ok=True)
    with open(os.path.join(set_dir, "sim_test", "sim_test.json"), "w", encoding="utf-8") as f:
        json.dump(dict(engine="mujoco", passed=sum(r["ok"] for r in rows), total=len(rows), tests=rows), f, indent=1)
    if verbose:
        print(f"{sum(r['ok'] for r in rows)}/{len(rows)} passed")
    return rows
