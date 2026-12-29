"""What engines that simulate a battery holder by its joint's position need, and the file does not say.

A holder is two bodies, its base and the sprung contact (a plate that slides, or a clip that turns), and
the spring is a drive of their joint. PhysX's articulations and Newton keep the position of that joint,
not the pose of the contact. Three things follow, written in the engine layers (physx.py, newton.py):

* **an articulation**: `PhysicsArticulationRootAPI` on the holder's root. A joint outside one is a
  constraint like a contact to PhysX: the spring won over the battery, and its plate sank 2 to 5 mm into
  the cell at 1/120 s. Newton refuses such a joint;
* **an armature**, inertia added to the joint. The plate weighs 1 g and its spring pushes with 4 to 8 N:
  alone it would cross the holder in one step. With 50 g more it holds the cell to 0.02 mm at 1/240 s, to
  about 0.1 mm at 1/120 s (AA, C, 18650 and 9V in the open-source PhysX SDK). The force on the cell at
  rest does not depend on it;
* **the position the joint starts from.** A holder stands empty in its own file, at rest, but a scene
  may seat a cell in it, its contact pushed back. An engine that starts from the joint, and finds no
  position, starts with the contact forward, through the cell.
"""

from __future__ import annotations

import math

from pxr import Gf, Sdf, Usd, UsdGeom, UsdPhysics

ARMATURE = {"linear": 0.05, "angular": 1e-5}  # kg on a plate; kg m² on a clip, whose contact is 14 mm away
STATE = "PhysicsJointStateAPI"  # a joint's starting position, read by PhysX and Newton
AXES = {"X": Gf.Vec3d(1, 0, 0), "Y": Gf.Vec3d(0, 1, 0), "Z": Gf.Vec3d(0, 0, 1)}


def degree_of_freedom(joint) -> str | None:
    """The one motion a joint leaves, as UsdPhysics names it; None for another prim."""
    if joint.IsA(UsdPhysics.PrismaticJoint):
        return "linear"
    return "angular" if joint.IsA(UsdPhysics.RevoluteJoint) else None


def loose(prim) -> bool:
    """Whether an asset has joints of its own and no articulation."""
    inside = list(Usd.PrimRange(prim))
    return any(p.IsA(UsdPhysics.Joint) for p in inside) and not any(
        p.HasAPI(UsdPhysics.ArticulationRootAPI) for p in inside
    )


def position(joint, cache: UsdGeom.XformCache | None = None) -> float:
    """Where a joint stands in the pose the stage gives: metres along its axis, or degrees about it."""
    cache = cache or UsdGeom.XformCache()
    j, frames = UsdPhysics.Joint(joint), []
    for body, at, turn in (
        (j.GetBody0Rel(), j.GetLocalPos0Attr(), j.GetLocalRot0Attr()),
        (j.GetBody1Rel(), j.GetLocalPos1Attr(), j.GetLocalRot1Attr()),
    ):
        local = Gf.Matrix4d(Gf.Rotation(Gf.Quatd(turn.Get() or Gf.Quatf(1))), Gf.Vec3d(at.Get() or Gf.Vec3f(0)))
        world = cache.GetLocalToWorldTransform(joint.GetStage().GetPrimAtPath(body.GetTargets()[0]))
        frames.append(local * world.RemoveScaleShear())
    second = frames[1] * frames[0].GetInverse()  # the second body's frame in the first's
    axis = AXES[joint.GetAttribute("physics:axis").Get()]
    if degree_of_freedom(joint) == "linear":
        return float(second.ExtractTranslation() * axis)
    q = second.ExtractRotationQuat()
    return math.degrees(2 * math.atan2(q.GetImaginary() * axis, q.GetReal()))


def write_state(joint) -> None:
    """The position a joint starts from, where the pose is not the one it takes at 0."""
    dof, at = degree_of_freedom(joint), position(joint)
    if dof and abs(at) > 1e-6:
        joint.AddAppliedSchema(f"{STATE}:{dof}")
        joint.CreateAttribute(f"state:{dof}:physics:position", Sdf.ValueTypeNames.Float).Set(at)


def off_pose(joint) -> bool:
    """Whether a joint's starting position is not the pose the stage gives."""
    dof = degree_of_freedom(joint)
    state = joint.GetAttribute(f"state:{dof}:physics:position")
    return bool(dof) and abs(position(joint) - ((state.Get() if state else None) or 0.0)) > 1e-5
