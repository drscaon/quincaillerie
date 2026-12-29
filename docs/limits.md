# Limits and roadmap

Everything Quincaillerie does not do or has not verified, stated plainly, and what comes next.

Part of the [Quincaillerie](../README.md) documentation.

## Limits

- **Wear is a state, not a process.** Wear, rust, oil, dirt, scratches and
  defects are drawn per instance when the asset is generated, and written
  into its visual and collision shapes and its friction: each part comes
  already worn differently, as parts do off a shelf. They do not evolve during
  a simulation: no contact or cycle count wears a part further. The
  distribution of each property is in [variation.md](variation.md).
- **Nominal, not measured.** Fastener dimensions come from public tables of
  the standards, not from the standards; cell dimensions and masses from one
  manufacturer's datasheet each; the holders' contact forces and spring
  preloads are estimates ([sources](sources.md) says which value comes from
  where). Under the head, the bearing face and the fillet are drawn within the
  tables' limits, but the fillet's curve is a straight line, and the chamfer at
  the tip (ISO 4753, not public) is an estimate over one pitch. A bolt's thread
  starts at once where its plain shank ends: the run-out of up to two pitches
  is not modelled. A cap screw's (ISO 4762) socket has sharp corners, its
  bottom is a 120° cone, and the rounding under its head is a 45° chamfer
  down to the bearing circle; knurled heads, stainless classes and
  countersunk heads are not made yet. Its 5g6g thread narrows the pitch
  diameter's band only: no major diameter is drawn, for any thread.
- **Friction comes from screw joints.** Each part's friction is drawn across
  the friction class that VDI 2230 gives its finish and lubrication (the
  [sources](sources.md)): those classes are measured on threads and under
  heads while tightening, at high contact pressure. They are the right range
  for threading, nut running and screwing; for a part sliding on a table they
  are an approximation. Brass is not in the classes (it takes bright steel's),
  class E has no upper limit (0.45 is the highest drawn), and how much rust
  and dirt raise friction is an estimate.
- **Plausible variation, not measured distributions.** Tolerances are drawn
  uniformly within the limits their sources give; the rest (defect sizes,
  wear, spring scatter) are realistic orders of magnitude. None is a
  statistic of a production line. Every defect changes the collision as
  well as the looks: crushed threads, bends, burrs, oval nuts, dished
  washers, dented cans (the can's collider is then in convex pieces) and
  corrosion crusts (a collider of their own).
- **Collision in pieces.** A thread is ≈ 1000 convex pieces: exact enough to
  screw, heavy for large scenes (a scene of 100 screws is 100 000 shapes).
  Engines that size their contact buffers in advance feel it first: loaded in
  [Newton](https://github.com/newton-physics/newton) (CPU), a scene of 3 M8
  screws, nuts and washers (4 224 shapes) filled its default buffer of
  210 600 contacts and the washers fell through the floor; with 400 000
  they rest, the buffer still full. Raise the engine's contact limits for
  threaded parts, keep them few per scene, or generate the parts that only
  need to fall, pile up and be grasped with `--collider simple`. In Isaac Lab
  with MuJoCo Warp, give each environment room for four contacts per piece of its
  parts (`nconmax`, and `measured:colliders` in `instances.csv`): beyond it
  contacts are dropped with a warning on the console, and the part falls through
  the floor (with two per piece, three nuts of eight did).
- **Batches of cells.** Instances of a threaded part all have the same number
  of colliders, as a batch in Isaac Lab needs; a dented cell has 240 more than a
  sound one ([why](physics.md#the-same-colliders-in-every-instance)).
- **Simple colliders do not screw or jam.** With `--collider simple` a nut
  slides freely over a shank and a crushed thread no longer stops it: the
  defect is still drawn, recorded and visible, but it is not physical. Bent
  shanks, oval nuts and dished washers keep their effect.
- **Dowel pins: no press fit.** A rigid-body engine cannot press a pin into
  a hole smaller than itself: in MuJoCo a pin with interference stops at the
  hole's entry, and Bullet (Blender) resolves the fit to about a micrometre
  only: a pin with interference may go in there, and `blender-test` judges
  only the pairs with at least 1 µm of clearance. The block is
  Quincaillerie's own design (4 d square, 1.5 d thick, a through hole with a
  45° entry chamfer from design guides), not a standard part; the pin's
  crowned end follows DIN 6325, whose numbers are public, where ISO 8734's are
  not; the pin's chamfer (`c ≈` in the
  tables) is not varied, and pins have no defects yet. ISO 2338 (unhardened,
  h8) pins are not made.
- **NIST task board pegs: the parts, not the board.** Each hole is a block of
  its own (IndustReal's 40 x 40 x 28 mm insert), not a hole in the task
  board's plate, and has one size, Factory's: what tolerance the board's
  holes are made to is not published. The holes have no entry chamfer
  (Factory's and IndustReal's tables give none). The pegs have no defects
  yet. The other parts of the board (gears, connectors, the M16 nut and
  bolt aside) are not made.
- **Simplified holders.** Generic designs (ABS boxes, a flat spring plate),
  not a product; no electrical contact model.
- **Blender springs start at rest.** See [Blender](physics.md#blender): a cell placed
  already seated is not pressed by the spring.
- **Small steps for small contacts.** In PhysX, nuts turn on their screws from
  steps of 1/240 s down; nuts hold, pegs and pins enter and batteries stay
  seated from 1/120 s down. In Newton's MuJoCo solver, whose contacts give a
  little, pegs and dowel pins enter their holes at 1/240 s, but there an M8 nut
  slips along its thread and a battery's spring sinks 0.2 to 0.5 mm into it:
  threads and springs need 1/1000 s (in Isaac Lab, more `num_substeps`), M20 threads
  1/500 s. That solver also needs several contacts per pair of colliders
  (`enable_multiccd`), or a part made of hulls stands on one point and sinks.
- **PhysX keeps 64 vertices of a hull.** Its layer gives a round peg or a dowel
  pin 64 of its 1024 or 3841 vertices: never larger than drawn, up to 0.1 mm
  smaller between two of them. On a GPU PhysX also keeps at most 64 faces, and
  drops more of a round one, up to 0.3 mm on an 8 mm peg.
- **Isaac Sim itself not run.** PhysX was run as its open-source SDK, built from
  source, on CPU
  ([report](https://github.com/drscaon/primvaria/blob/main/docs/trials/physx-sdk-cpu.md)):
  Isaac Sim's own importer, its GPU solver and its rendering were not.

## Roadmap

1. Tools that go with the parts: screwdriver bits and screwdrivers, hex keys
   and wrenches matched to the drives (`--with tool`), and tapped bases.
2. More fasteners: countersunk (ISO 10642) and pan head screws; knurled
   heads and stainless classes for cap screws.
3. A test in Isaac Sim itself, on a GPU; CAD export (STEP) of the same parametric parts.
4. Assembly tasks: torque, misalignment tolerances, success labels.
