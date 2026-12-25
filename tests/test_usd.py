"""The OpenUSD assets: physics description, one visual mesh per rigid body, materials, variants."""

import os

import numpy as np
import pytest
from pxr import Gf, Usd, UsdGeom, UsdPhysics, UsdShade

from quincaillerie import contract
from quincaillerie.batteries import FLOOR_T, holder_design, spring_design, write_holder
from quincaillerie.catalog import CELLS


def _open(res, name):
    f = [p["file"] for p in res.parts if p["name"] == name][0]
    return Usd.Stage.Open(os.path.join(res.out_dir, f))


def _bodies(st):
    return [p for p in st.Traverse() if p.HasAPI(UsdPhysics.RigidBodyAPI)]


def test_every_asset_opens_with_its_materials(small_set):
    for p in small_set.parts:
        st = _open(small_set, p["name"])
        assert UsdGeom.GetStageMetersPerUnit(st) == 1.0 and UsdGeom.GetStageUpAxis(st) == "Z"
        for prim in st.Traverse():
            assert prim.GetTypeName() != "", f"typeless prim {prim.GetPath()} (Blender drops its transform)"
            if prim.IsA(UsdGeom.Mesh) and UsdGeom.Imageable(prim).ComputePurpose() != "guide":
                for ss in UsdGeom.Subset.GetAllGeomSubsets(UsdGeom.Imageable(prim)) or [prim]:
                    mat, _ = UsdShade.MaterialBindingAPI(
                        ss.GetPrim() if hasattr(ss, "GetPrim") else ss
                    ).ComputeBoundMaterial()
                    assert mat and mat.GetSurfaceOutput().HasConnectedSource(), f"{ss} has no resolved material"


def test_one_visual_mesh_per_rigid_body(small_set):
    for p in small_set.parts:
        st = _open(small_set, p["name"])
        bodies = _bodies(st)
        assert bodies
        paths = {b.GetPath() for b in bodies}
        for b in bodies:
            ma = UsdPhysics.MassAPI(b)
            assert ma.GetMassAttr().Get() > 0 and min(ma.GetDiagonalInertiaAttr().Get()) > 1e-12
            vis = [
                q
                for q in Usd.PrimRange(b)
                if q.IsA(UsdGeom.Mesh)
                and not q.HasAPI(UsdPhysics.CollisionAPI)
                and q.GetName() != "spring_coil"
                and not any(a.GetPath() in paths for a in [q.GetParent(), q.GetParent().GetParent()] if a != b)
            ]
            assert len(vis) == 1, f"{b.GetPath()}: {len(vis)} visual meshes"
            cols = [q for q in Usd.PrimRange(b) if q.HasAPI(UsdPhysics.CollisionAPI)]
            assert cols and all(UsdGeom.Imageable(c).ComputePurpose() == "guide" for c in cols)


def test_fastener_mass_and_variants(small_set):
    st = _open(small_set, "ISO4017_M4x10")
    root = st.GetDefaultPrim()
    m = UsdPhysics.MassAPI(root).GetMassAttr().Get()
    # steel cylinder of the pitch diameter + hex head: about 1.4 g
    d2, L, s, k = 0.00354, 0.010, 0.007, 0.0028
    approx = 7850 * (np.pi * d2**2 / 4 * L + np.sqrt(3) / 2 * s**2 * k)
    assert abs(m - approx) / approx < 0.08
    vs = root.GetVariantSets().GetVariantSet("finish")
    assert len(vs.GetVariantNames()) == 6 and vs.GetVariantSelection() == "zinc_clear"
    assert root.GetAttribute("quincaillerie:compatibleWith").Get() == ["ISO4032_M4", "ISO7089_M4"]


def test_holder_joints_and_spring(small_set):
    st = _open(small_set, "Holder_AA")
    base = st.GetPrimAtPath("/Holder_AA/base")
    assert not UsdPhysics.RigidBodyAPI(base).GetKinematicEnabledAttr().Get()  # a holder falls like any part
    j = UsdPhysics.PrismaticJoint(st.GetPrimAtPath("/Holder_AA/Joints/spring"))
    assert j.GetBody0Rel().GetTargets()[0] == base.GetPath()
    assert st.GetPrimAtPath(j.GetBody1Rel().GetTargets()[0]).HasAPI(UsdPhysics.RigidBodyAPI)
    k = UsdPhysics.DriveAPI(j.GetPrim(), "linear").GetStiffnessAttr().Get()
    assert abs(k - spring_design(3.5, 5.0, max(5.0, 0.45 * 14.5))[0]) < 1e-6
    # underside at z = 0: the lowest collider of the base touches the asset origin's plane
    cache = UsdGeom.XformCache()
    zs = []
    for c in Usd.PrimRange(base):
        if c.IsA(UsdGeom.Cube):
            M = cache.GetLocalToWorldTransform(c)
            zs += [M.Transform((x, y, z))[2] for x in (-0.5, 0.5) for y in (-0.5, 0.5) for z in (-0.5, 0.5)]
    assert abs(min(zs)) < 1e-9
    assert abs(cache.GetLocalToWorldTransform(base).ExtractTranslation()[2] - FLOOR_T * 1e-3) < 1e-12
    assert holder_design("AA")["x_free"] > holder_design("AA")["x_seat"]


@pytest.mark.parametrize("fmt", list(CELLS))
def test_a_holders_mass_is_spread_as_its_boxes(tmp_path, fmt):
    """Base, spring plate and clip: centre of mass and inertia against the body's own colliders. The
    base had the inertia of a solid block of its outer size, the clip that of its plate alone."""
    path = str(tmp_path / "holder.usda")
    write_holder(path, fmt)
    st = Usd.Stage.Open(path)
    cache = UsdGeom.XformCache()
    bodies = _bodies(st)
    assert len(bodies) == 2
    for body in bodies:
        volume, centre, spread = [], [], []
        for box in Usd.PrimRange(body):
            if box.HasAPI(UsdPhysics.CollisionAPI):
                M = np.array(cache.ComputeRelativeTransform(box, body)[0])  # rows: its axes, its centre
                half = M[:3, :3] * UsdGeom.Cube(box).GetSizeAttr().Get() / 2
                volume.append(8 * abs(np.linalg.det(half)))
                centre.append(M[3, :3])
                spread.append(half.T @ half / 3)  # mean of x x^T over the box, about its centre
        w = np.array(volume) / sum(volume)
        com = w @ np.array(centre)
        S = sum(wi * (Si + np.outer(c - com, c - com)) for wi, Si, c in zip(w, spread, centre, strict=True))
        mass = UsdPhysics.MassAPI(body)
        assert np.allclose(mass.GetCenterOfMassAttr().Get(), com, atol=1e-7), body.GetPath()
        axes = np.array(Gf.Matrix3d(Gf.Quatd(mass.GetPrincipalAxesAttr().Get())))  # rows: the principal axes
        written = axes.T @ np.diag(mass.GetDiagonalInertiaAttr().Get()) @ axes
        expected = mass.GetMassAttr().Get() * (np.trace(S) * np.eye(3) - S)
        assert np.allclose(written, expected, rtol=0, atol=1e-5 * np.trace(expected)), body.GetPath()


def test_scene_references_resolve(small_set):
    st = Usd.Stage.Open(small_set.scene)
    for p in st.GetPrimAtPath("/World").GetChildren():
        if p.HasAuthoredReferences():
            assert p.GetChildren(), f"{p.GetPath()}: reference not resolved"
    names = [p.GetName() for p in st.GetPrimAtPath("/World").GetChildren()]
    assert sum(n.startswith("ISO4017_M4x10_") for n in names) == 2  # --count 2
    assert "assembly_ISO4032_M4" in names and "assembly_Cell_AA" in names
    bodies = [p for p in st.Traverse() if p.HasAPI(UsdPhysics.RigidBodyAPI)]
    assert len(bodies) == 2 * (4 + 2) + 3 + 3  # each part twice (a holder is 2 bodies), plus the assemblies


def test_every_part_rests_on_z_0_of_its_file(varied_set):
    """Contract, section 3: a standalone part's underside is at z = 0, so that referenced onto a
    floor at z = 0 it rests on it, neither in it nor above it: screws standing on their heads,
    cylindrical cells lying, coin cells and holders flat (colliders and visuals alike)."""
    from pathlib import Path

    purposes = [UsdGeom.Tokens.default_, UsdGeom.Tokens.render, UsdGeom.Tokens.guide]
    files = [f for f in sorted((Path(varied_set.out_dir) / "assets").glob("*.usd*")) if not contract.is_engine_layer(f)]
    assert {f.name.split("_")[0] for f in files} >= {"ISO4017", "ISO4032", "Cell", "Holder"}
    for f in files:
        stage = Usd.Stage.Open(str(f))
        box = UsdGeom.BBoxCache(Usd.TimeCode.Default(), purposes).ComputeUntransformedBound(stage.GetDefaultPrim())
        assert abs(box.ComputeAlignedRange().GetMin()[2]) < 1e-9, f.name


def _pieces(V, F):
    """The connected pieces of a triangle mesh, corners at the same place counted as one."""
    u, inv = np.unique(V.round(8), axis=0, return_inverse=True)
    F = inv.reshape(-1)[F]
    label = np.arange(len(u))
    while True:  # every corner takes the smallest label of its triangles
        low = label[F].min(1)
        new = label.copy()
        np.minimum.at(new, F.ravel(), np.repeat(low, 3))
        if (new == label).all():
            break
        label = new
    for k in np.unique(label[F[:, 0]]):
        yield u, F[label[F[:, 0]] == k]


def test_every_piece_of_a_visual_mesh_faces_outward(tmp_path):
    """A renderer that culls back faces shows nothing of a piece whose triangles turn inward."""
    from quincaillerie import generate, resolve

    parts = resolve("screw", "M6", 12, ["nut", "washer"]) + resolve("cap_screw", "M8", 20)
    parts += resolve("pin", "8", 24, ["pin_block"]) + resolve("peg", "rect_8", with_=["peg_hole"])
    for cell in ("AA", "9V", "CR2032"):
        parts += resolve("cell", cell, with_=["holder"])
    res = generate(parts, str(tmp_path), "outward", vary=(), detail="low")
    for p in res.parts:
        st = _open(res, p["name"])
        for q in st.Traverse():
            if not q.IsA(UsdGeom.Mesh) or q.HasAPI(UsdPhysics.CollisionAPI):
                continue
            m = UsdGeom.Mesh(q)
            V = np.array(m.GetPointsAttr().Get(), float)
            F = np.array(m.GetFaceVertexIndicesAttr().Get()).reshape(-1, 3)
            for u, f in _pieces(V, F):
                T = u[f] - u[f].reshape(-1, 3).mean(0)
                volume = np.einsum("ij,ij->", T[:, 0], np.cross(T[:, 1], T[:, 2])) / 6
                assert volume > 0, f"{q.GetPath()}: a piece of {len(f)} triangles is inside out"
