"""A battery holder's spring in the engine layers: an articulation, an armature, and where it starts."""

import pytest
from pxr import Usd, UsdPhysics

from quincaillerie import generate, newton, physx, resolve, springs
from quincaillerie.sim import checks
from quincaillerie.sim.mujoco_model import convert


@pytest.fixture(scope="module", params=["AA", "CR2032"])
def seated(request, tmp_path_factory):
    """A cell seated in its holder, the contact pushed back: a scene of the checks."""
    parts = resolve("cell", request.param, with_=["holder"])
    out = generate(parts, tmp_path_factory.mktemp("set"), count=1, seed=11, detail="low", defect_rate=0).out_dir
    return next(s for s in checks.build_test_scenes(out) if s[1] == "seated")


def _joint(stage):
    return next(p for p in stage.Traverse() if springs.degree_of_freedom(p))


@pytest.mark.parametrize(("engine", "armature"), [(physx, "physxJointAxis:{}:armature"), (newton, "newton:armature")])
def test_the_layer_starts_the_contact_where_the_scene_puts_it(seated, engine, armature):
    _, _, path, _ = seated
    layer = engine.write_overlay(path)
    assert engine.check(layer) == []
    stage = Usd.Stage.Open(str(layer))
    joint = _joint(stage)
    dof = springs.degree_of_freedom(joint)
    start = joint.GetAttribute(f"state:{dof}:physics:position").Get()
    assert abs(start) > (0.001 if dof == "linear" else 1)  # pushed back by millimetres, or degrees
    assert start == pytest.approx(springs.position(joint), rel=1e-5)
    limits = [joint.GetAttribute(f"physics:{end}Limit").Get() for end in ("lower", "upper")]
    assert limits[0] <= start <= limits[1]
    assert joint.GetAttribute(armature.format(dof)).Get() == pytest.approx(springs.ARMATURE[dof])
    assert any(p.HasAPI(UsdPhysics.ArticulationRootAPI) for p in stage.Traverse())
    joint.GetAttribute(f"state:{dof}:physics:position").Set(0.0)
    assert springs.off_pose(joint)


def test_mujoco_seats_the_cell_with_the_spring_pushed_back(seated):
    """The seated check once started with the spring at rest: the contact did not press on the cell."""
    mujoco = pytest.importorskip("mujoco")
    name, kind, path, info = seated
    stage = Usd.Stage.Open(path)
    model = mujoco.MjModel.from_xml_string(convert(stage))
    joint = _joint(stage)
    j = model.joint(joint.GetName())
    unit = 1 if springs.degree_of_freedom(joint) == "linear" else 180 / 3.141592653589793
    assert model.qpos0[j.qposadr[0]] * unit == pytest.approx(springs.position(joint), rel=1e-4)
    ok, message, _ = checks.check_scene(name, kind, path, info)
    assert ok, message
