"""What only PhysX reads is a layer over each file, not part of the file."""

import glob
import os

import numpy as np
import pytest
from pxr import Sdf, Usd, UsdGeom, UsdPhysics
from scipy.spatial import ConvexHull

from quincaillerie import contract, generate, hulls, physx, resolve
from quincaillerie.sim.checks import inventory
from quincaillerie.validate import validate


@pytest.fixture(scope="module")
def pack(tmp_path_factory):
    parts = resolve("screw", "M6", length=16, with_=["nut", "washer"])
    return generate(parts, tmp_path_factory.mktemp("set"), count=2, seed=1, detail="low").out_dir


def _files(pack):
    files = sorted(glob.glob(os.path.join(pack, "**", "*.usd*"), recursive=True))
    return [f for f in files if not contract.is_engine_layer(f)], [f for f in files if physx.is_overlay(f)]


def test_the_files_hold_no_engine_data(pack):
    mains, _ = _files(pack)
    assert len(mains) == 8  # 6 parts, the materials and the scene
    for f in mains:
        assert physx.engine_data(Usd.Stage.Open(f)) == [], f


def test_every_part_and_the_scene_have_a_physx_layer(pack):
    mains, layers = _files(pack)
    expected = [str(physx.overlay_path(f)) for f in mains if "materials" not in f]
    assert layers == sorted(expected)
    for layer in layers:
        assert physx.check(layer) == [], layer
        assert validate(layer) == [], layer  # the OpenUSD validators
    assert physx.main([pack]) == 0


def test_a_thread_asks_for_a_smaller_contact_offset_than_a_cell(pack, tmp_path):
    screw = next(a for a in inventory(pack).values() if a["kind"] == "screw")
    stage = Usd.Stage.Open(str(physx.overlay_path(screw["file"])))
    root = stage.GetDefaultPrim()
    assert root.GetAttribute(physx.ASKED).Get() == pytest.approx(0.0001)
    assert root.GetAttribute("physxRigidBody:solverPositionIterationCount").Get() == 32
    colliders = [p for p in stage.Traverse() if p.HasAPI(UsdPhysics.CollisionAPI)]
    assert len(colliders) > 100
    assert {round(c.GetAttribute("physxCollision:contactOffset").Get(), 6) for c in colliders} == {0.0001}
    cells = generate(resolve("cell", "AA"), tmp_path, count=1, scene=False).out_dir
    cell = next(iter(inventory(cells).values()))
    stage = Usd.Stage.Open(str(physx.overlay_path(cell["file"])))
    body = next(p for p in stage.Traverse() if p.HasAPI(UsdPhysics.RigidBodyAPI))
    assert body.GetAttribute("physxRigidBody:solverPositionIterationCount").Get() == 16
    collider = next(p for p in stage.Traverse() if p.HasAPI(UsdPhysics.CollisionAPI))
    assert collider.GetAttribute("physxCollision:contactOffset").Get() == pytest.approx(0.0005)


def test_the_scene_layer_references_the_layers_of_its_parts(pack):
    layer = os.path.join(pack, "scene_physx.usda")
    text = open(layer).read()
    assert "physxCollision" not in text  # nothing repeated: the parts' own layers say it
    assert list(Sdf.Layer.FindOrOpen(layer).subLayerPaths) == ["./scene.usda"]
    for name in inventory(pack):
        assert f"@./assets/{name}_physx.usda@" in text
    stage = Usd.Stage.Open(layer)
    bodies = [p for p in stage.Traverse() if p.HasAPI(UsdPhysics.RigidBodyAPI)]
    assert len(bodies) >= 6
    assert all("PhysxRigidBodyAPI" in physx._authored(b) for b in bodies)
    assert not stage.GetPrimAtPath(physx.GROUND).GetAttribute("physxCollision:contactOffset")


def test_layers_are_not_assets(pack):
    """The inventory of a set and its table list the parts, not their layers."""
    assert sorted(inventory(pack)) == sorted(os.path.splitext(os.path.basename(f))[0] for f in _files(pack)[0][:6])


def test_no_layer_without_physics(tmp_path):
    out = generate(resolve("nut", "M6"), tmp_path, count=1, detail="low", physics=False).out_dir
    assert glob.glob(os.path.join(out, "**", "*_physx.usda"), recursive=True) == []
    assert (
        not Usd.Stage.Open(glob.glob(os.path.join(out, "assets", "*.usdc"))[0])
        .GetDefaultPrim()
        .GetAttribute(physx.ASKED)
    )


def _hulls(file):
    """The hull colliders of a file: {path: its points in the world, in millimetres}."""
    stage = Usd.Stage.Open(str(file))
    cache = UsdGeom.XformCache()
    found = {}
    for prim in filter(hulls.is_hull, stage.Traverse()):
        points = np.asarray(prim.GetAttribute("points").Get(), float)
        matrix = np.array(cache.GetLocalToWorldTransform(prim))
        found[str(prim.GetPath())] = (points @ matrix[:3, :3] + matrix[3, :3]) * 1000
    return found


def test_a_hull_is_the_same_shape_in_millimetres(pack):
    for a in inventory(pack).values():
        layer = physx.overlay_path(a["file"])
        file, ours = _hulls(a["file"]), _hulls(layer)
        assert file and file.keys() == ours.keys()
        for path in list(file)[:: max(1, len(file) // 40)]:
            if len(ours[path]) == len(file[path]):
                np.testing.assert_allclose(ours[path], file[path], atol=1e-4)
        stage = Usd.Stage.Open(str(layer))
        local = np.asarray(stage.GetPrimAtPath(path).GetAttribute("points").Get())
        assert np.abs(local).max() > 0.5  # millimetres, not metres


def test_a_hull_of_too_many_vertices_keeps_64_of_them(tmp_path):
    """A round peg's hull has 1024. PhysX would put a shape of 64 around it, which does not enter the hole."""
    pegs = generate(resolve("peg", "round_8"), tmp_path, count=1, detail="low", scene=False).out_dir
    peg = next(iter(inventory(pegs).values()))["file"]
    ((path, file),) = _hulls(peg).items()
    (ours,) = _hulls(physx.overlay_path(peg)).values()
    assert len(ConvexHull(file).vertices) > 1000
    assert len(ours) == len(ConvexHull(ours).vertices) == 64
    planes = ConvexHull(file).equations
    assert (ours @ planes[:, :3].T + planes[:, 3]).max() < 1e-3  # inside the peg, never out of it
    planes = ConvexHull(ours).equations
    assert (file @ planes[:, :3].T + planes[:, 3]).max() < 0.12  # and close to it
    stage = Usd.Stage.Open(str(physx.overlay_path(peg)))
    mesh = UsdGeom.Mesh(stage.GetPrimAtPath(path))
    corners = np.reshape(mesh.GetFaceVertexIndicesAttr().Get(), (-1, 3))
    a, b, c = (np.asarray(mesh.GetPointsAttr().Get(), float)[corners[:, i]] for i in range(3))
    volume = np.einsum("ij,ij->i", np.cross(a, b), c).sum() / 6  # a closed surface, facing out
    assert volume == pytest.approx(ConvexHull(ours).volume, rel=1e-6)


def test_check_finds_a_hull_that_is_not_the_files(pack, tmp_path):
    nut = next(a for a in inventory(pack).values() if a["kind"] == "nut")["file"]
    copy = tmp_path / os.path.basename(physx.overlay_path(nut))
    os.symlink(nut, tmp_path / os.path.basename(nut))
    stage = Usd.Stage.Open(str(physx.overlay_path(nut)))
    hull = next(filter(hulls.is_hull, stage.Traverse()))
    points = np.asarray(hull.GetAttribute("points").Get())
    hull.GetAttribute("points").Set((points * 1.01).tolist())
    stage.GetRootLayer().Export(str(copy))
    assert any("hull is not the file's" in p for p in physx.check(copy))
    hull.GetAttribute("points").Set(points.tolist())
    hull.RemoveProperty("xformOp:scale")
    stage.GetRootLayer().Export(str(copy))
    assert any("millimetres" in p for p in physx.check(copy))
