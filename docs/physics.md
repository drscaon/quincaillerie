# Physics: fits, colliders and checks

The thread fit classes, the dowel pin fits, thread and simple colliders, the Blender add-on, and the MuJoCo and Blender checks with their results.

Part of the [Quincaillerie](../README.md) documentation.

## Blender

Blender's USD importer reads geometry and materials but ignores UsdPhysics:
imported as is, a holder is three loose objects and a nut a convex lump that
cannot go on a screw. The add-on fixes that once and for all:

1. `quincaillerie blender-addon` writes `quincaillerie_physics.zip`.
2. In Blender (4.4 or later): Edit > Preferences > Get Extensions > Install
   from Disk, pick the zip.
3. File > Import > Universal Scene Description, as usual: every body gets its
   rigid body, every joint its constraint. Press Play.

On import it moves each body's origin to its centre of mass (Blender uses the
origin as centre of mass), makes its collision shape a compound of the USD
shapes (rebuilt from the file, cylinders with 96 sides instead of the
importer's 20), sets mass, friction and small collision margins, turns
joints into Generic Spring constraints with the USD limits, stiffness and
damping, keeps holder coils attached to their spring plate, and sets the
rigid body world to 2000 substeps per second.

Without installing it, the same add-on runs as a script: this opens Blender on
a file, its physics set up.

```bash
quincaillerie generate cell AA --with holder
quincaillerie blender-addon --out quincaillerie_physics.py
blender -P quincaillerie_physics.py -- output/Cell_AA/scene.usda
```

Bullet takes a spring's rest position from the first frame, so a cell placed
already seated in its holder is held by the holder's shape but without the
spring's push: it stays seated, it is not pressed.

## Checks

`quincaillerie sim-test` (MuJoCo, CPU) and `quincaillerie blender-test`
(Blender rigid bodies) build the same small OpenUSD scenes, with the assets
referenced and a floor at z = 0, saved under `sim_test/scenes/`:

| Check | Scene | Pass when |
|---|---|---|
| drop | each part, tilted, dropped from 4–5 cm | rests on the floor: lowest point within 0.35 mm of it, vertical speed below 1 mm/s (round cells may keep rolling) |
| nut_on_screw | a nut on its screw, both dropped | the nut stays on its thread: shift below half a pitch, off-axis below 0.3 mm |
| holder | an empty holder on the floor | the base settles (0.3 mm) and the plate or clip stays put in the base's frame (0.05 mm) |
| seated | a cell in its holder, on the floor | relative to the holder, the cell stays within the holder's side play (+0.6 mm), the contact moves less than 0.3 mm |
| insertion (MuJoCo) | a cell put into its holder by a hand of bounded force and released, then the same reversed; see [Insertion](#insertion) | seated (at rest: below 1 mm/s on average over the last 0.2 s, level, against the + contact, its centre shifted by half its own length deficit; on the bed, or, for a cell thinner than nominal down to its datasheet's minimum, held by its contacts up to 1 mm above it), spring at the compression *this* holder should get from *this* cell (its drawn preload and the cell's drawn length), force (its mean over the last 0.2 s) within 10 % (coin clips: 15 %, the contact point is estimated); reversed: wrong polarity, or refused by the keying (9 V) |
| pin_in_block | a dowel pin held 0.5 mm above its block's hole, aligned, then released (every pin with every block of its diameter, up to 8 pairs) | with clearance (zero or more, from the drawn sizes): it drops through to the floor, upright (tilt below 2°); with interference: it stops at the entry, past its chamfer by at most a quarter of the block's thickness. Blender judges the pairs with at least 1 µm of clearance and skips the others, see [Dowel pins](#dowel-pins) |
| peg_in_hole | a NIST task board peg held 0.5 mm above its block's blind hole, aligned, then released (every peg with every hole of its size, up to 4 pairs); a rectangular peg also turned by 10° | it drops to the hole's floor (within 0.35 mm), upright (tilt below 2°), centred (0.5 mm), a rectangular peg's yaw within the hole's play; turned by 10°, it rests on the block's top. See [NIST task board pegs](#nist-task-board-pegs) |
| screwing (MuJoCo, `--screwing`) | a nut driven 1 turn/s on a fixed screw, then back | advance per turn within 5 % of the pitch |
| jam (MuJoCo, `--defects`) | a sound nut driven with a light torque towards the crushed thread of a screw, and the same on a sound screw | it stops at the damage: it travels at least a quarter pitch less than on the sound screw |

With varied instances, nut-on-screw pairs and assemblies are made of
instances without defects; the defective ones are dropped like the others,
and the crushed threads are checked by the jam test.

### Results

`quincaillerie generate all --nominal` then the checks of the whole
catalogue (85 assets: 55 screws, bolts, cap screws, nuts, washers and cells,
10 dowel pins, 10 pin blocks and 10 holders), one CPU core, Quincaillerie
0.8.0b1, MuJoCo 4.0 and Blender 5.3 (`bpy`), on 3 December 2026 (the MuJoCo column is the same with MuJoCo 4.1):

| Check | MuJoCo | Blender (add-on) | Blender, rigid bodies added by hand |
|---|---|---|---|
| drop (75 parts) | 75/75 | 75/75 | 63/75: five round cells, the M8, M12, M16 and M20 cap screws and three dowel pins still roll or move (above 1 mm/s) when the check ends |
| nut on screw (M3–M20) | 9/9, the nut settles 0.10–0.13 mm (its flank clearance) | 9/9 | 0/9: the nut's convex hull fills the hole and is ejected |
| empty holder (10) | 10/10 | 10/10 | 0/10: base and plate fall apart |
| cell seated in its holder (10) | 10/10 | 10/10 | 0/10 |
| pin in its block (2–20 mm, F8, the middle of each class: 4 to 11 µm of clearance) | 10/10, each pin on the floor through its hole | 10/10 | 0/10: the block's convex hull fills the hole and the pin stays on top |
| insertion (10 formats, both ways; run again on 24 December 2026, MuJoCo 4.1 and 4.2) | 20/20 | | |
| screwing (M3–M20, `--screwing`) | 9/9: 0.497–0.501, 0.699–0.701, 0.799–0.802, 1.000–1.003, 1.248–1.249, 1.498–1.500, 1.745–1.756, 1.997–2.002, 2.499–2.509 mm per turn, tightening and loosening | | |

Varied pins and blocks, `generate pin D --with pin_block --hole-class K
--count 3 --seed 5` for D = 2, 8, 20 and K = H7, G7, F8 (8 pairs each, 72 in
all): in MuJoCo 72/72, 34 pins in and 38 stopped at the entry, each as its
drawn fit says; in Blender 27/27 judged (the pairs with at least 1 µm of
clearance), 45 skipped.

The last column is what happens without the add-on: each part made a rigid
body by hand, so Blender wraps it in one convex hull. That is the reason the
add-on exists, not a failure of the files; CI runs the add-on's checks, and
`blender-test --mode naive` shows the difference. The MuJoCo
checks of the catalogue take about four and a half minutes, Blender's about
six and a half with the add-on and two by hand; screwing, about a minute per size.

A varied batch, `quincaillerie generate all --count 5 --defect-rate 0.2
--seed 11` (205 instances, 33 of them with a defect: 9 crushed threads, 11
dished washers, 2 bent screws, 2 burrs, 1 oval nut, 2 dented cans, 6 corroded
terminals), then `sim-test --defects` and `blender-test` (results of
0.3.0b1; since then a dent and a crust are in the colliders, and the seating
and insertion checks take the sound cells, as the screwing check takes the
sound threads: `tests/test_physical_defects.py` checks the defects in
MuJoCo):

| Check | MuJoCo | Blender (add-on) |
|---|---|---|
| drop (155 parts) | 155/155 | 155/155 |
| nut on screw (2 pairs per size) | 14/14 | 14/14 |
| empty holder (50) | 50/50 | 50/50 |
| cell seated in its holder (50) | 50/50 | 50/50 |
| insertion (the 42 sound cells, both ways; run again on 24 December 2026) | 84/84, each against its own drawn spring and cell | |
| jam (crushed screws) | 3/3: the nut stops after 0.5–1.2 mm, where it runs 1.5–2.4 mm on a sound screw | |

### Insertion

A hand holds the cell by its centre and moves it along a path. It is no weld:
it pushes with at most three times the holder's contact force along each of
its axes (6 N for an LR44, 18 N for a D cell), so a cell that does not fit
stays out. A cell goes into a cradle the way a person puts it in: tilted by
12°, its far end over the + contact, it is pushed along its own axis against
the spring until that end is past the contact, laid down and let go. A coin
cell slides under its clip.

The hand needs 3.7 N (AAA) to 9.3 N (21700) for the cradles and the 9 V, about
1.5 times the contact force, because the cell goes in with the spring pressed
further than at rest; 3.6 N for an LR44 and 5.2 N for a CR2032 (MuJoCo 4.2).
A 9 V the wrong way round stays on top of the terminal slots under the hand's
12 N, and a D cell or a 9 V aimed 2 mm into the + contact stays out. Varied
cells and holders, `generate cell F --with holder --count 24 --defect-rate 0
--seed 100` for the ten formats, pass both ways: 480 insertions out of 480. In
3 of the 96 insertions of coin cells, an edge catches for an instant on the
corner of the clip and the hand reaches its limit.

Once let go, every cradle spring is compressed to its design within 0.03 mm,
with its design force within 1 % (AA: 4.98/5.0 mm, 3.48 N for 3.5 N); the
coin clips press with 2.84 N (CR2032, 3.0 N designed) and 1.84 N (LR44,
2.0 N).

## Simple colliders

A threaded fastener collides as its helix, in convex pieces: 864 for an
M8 × 30 screw. That is what lets a nut screw on and a crushed thread
jam, and it is heavy for scenes with many parts. When parts only need to
fall, pile up and be grasped, generate them with their envelope alone:

```bash
quincaillerie generate screw M8 --with nut,washer --count 100 --collider simple   # a minute or two
quincaillerie sim-test output/ISO4017_M8x30 --scene      # the whole scene settles (MuJoCo)
```

| Part | `thread` | `simple` |
|---|---|---|
| Screw | the helix, a core and the head (864 pieces at M8 × 30) | a smooth shank at the major diameter and the head |
| Nut | the internal helix (200 pieces at M8) | twelve wedges around a smooth bore, never narrower than the screw |
| Washer | 24 ring sectors around a bore never narrower than d1 | 8 ring sectors, the same bore |

The visual mesh, the mass, the inertia, the materials and every drawn value
are the same in both: only the collision changes, and each file says which
it has (`quincaillerie:collision`, and `measured:colliders` in
`instances.csv`). A scene of 100 screws, 100 nuts and 100 washers (303
bodies) settles on the floor in MuJoCo 4.0 in about 25 s on one CPU; the
scene lays the instances out 25 to a row on a floor that covers them all.
`sim-test` skips the tests that need a thread (a nut held on a screw,
screwing, jamming) for parts with simple colliders.

## The same colliders in every instance

Newton, and so Isaac Lab, can give each environment of a batch its own
instance of a part, provided they all have as many colliders. A thread's
number of pieces follows its length, its height and its defects, so a screw
cut short by its tolerance had fewer than the next one, and Isaac Lab refused
the pair. Every instance of a threaded preset now has the number the longest
one needs: small spare pieces (`Collision/spare_*`), in a column deep inside the core of a
screw or the wall of a nut where nothing reaches them, make up the difference,
5 % of the pieces on average. `measured:colliders` in `instances.csv` counts
them.

Three things still change the number, and must stay fixed in a batch: the size
and length, `--collider simple` with bent shanks, and the defects of a cell
(a dented can is 240 convex pieces, a sound one a cylinder). For the last two,
generate with `--defect-rate 0` or `--no-vary defect`.

## Thread fit

The play of each thread is drawn inside the usual commercial fit, a 6g screw
in a 6H nut, and recorded as `clearance_mm` and `thread_class`. A socket head
cap screw (ISO 4762) of property class 12.9, the default, is 5g6g: its pitch
diameter is held to grade 5, 0.8 of the grade 6 band, in the same position g
(the 6 is its major diameter's grade, which the generator does not vary);
classes 8.8 and 10.9 are 6g. The limits
are computed from the public formulas of the ISO metric thread tolerance
system ([`fits.py`](https://github.com/drscaon/quincaillerie/blob/main/src/quincaillerie/fits.py)),
not copied from the standard's tables; they land within 5 % of the values
printed in handbooks, which a test checks for M3 to M20.

| Size | Screw 6g, clearance per side (mm) | Nut 6H, clearance per side (mm) |
|---|---|---|
| M3 | 0.015–0.049 | 0.015–0.052 |
| M4 | 0.015–0.056 | 0.015–0.059 |
| M5 | 0.015–0.059 | 0.015–0.062 |
| M6 | 0.015–0.068 | 0.015–0.073 |
| M8 | 0.015–0.075 | 0.015–0.080 |
| M10 | 0.016–0.081 | 0.015–0.086 |
| M12 | 0.017–0.091 | 0.015–0.098 |
| M16 | 0.018–0.097 | 0.015–0.103 |
| M20 | 0.021–0.107 | 0.015–0.113 |

| Size | Cap screw 5g6g (class 12.9), clearance per side (mm) |
|---|---|
| M3 | 0.015–0.042 |
| M4 | 0.015–0.047 |
| M5 | 0.015–0.050 |
| M6 | 0.015–0.057 |
| M8 | 0.015–0.063 |
| M10 | 0.016–0.068 |
| M12 | 0.017–0.076 |
| M16 | 0.018–0.081 |
| M20 | 0.021–0.090 |

`--thread-play` chooses how: `class` (default) draws across the band;
`middle` gives every instance the middle of its band, so the play no longer
depends on the seed; `legacy` draws in the range used before the fit classes
(1.6–8 % of the pitch) and gives, for a seed, exactly the clearances of 0.2.0b1
and earlier. The choice moves the clearance only: every other
drawn value of an instance stays the same.

Two simplifications. The draw is uniform across the band, where a real
production run clusters around its middle. And no part is tighter than
0.015 mm per side, so that the collision pieces can slide: a real 6H nut may
have no play of its own, and the tightest 6g screw has 0.010 to 0.017 mm.

## Dowel pins

A dowel pin (ISO 8734) is ground to m6: always a few micrometres over its
nominal diameter. The hole of its block is reamed to H7, G7 or F8
(`--hole-class`, F8 by default). Each pin and each hole draws its diameter
uniformly across its class, and the files record both
(`quincaillerie:diameter`, `quincaillerie:holeDiameter`, and in
`instances.csv` `variation:diameter_dmm`, `variation:hole_dmm`), so the fit
of any pair is known. The limits are the ISO 286 values printed in public
tables ([sources](sources.md)), in µm:

| Diameter (mm) | Pin m6 | Hole H7 | Hole G7 | Hole F8 |
|---|---|---|---|---|
| 2, 3 | +2 to +8 | 0 to +10 | +2 to +12 | +6 to +20 |
| 4, 5, 6 | +4 to +12 | 0 to +12 | +4 to +16 | +10 to +28 |
| 8, 10 | +6 to +15 | 0 to +15 | +5 to +20 | +13 to +35 |
| 12, 16 | +7 to +18 | 0 to +18 | +6 to +24 | +16 to +43 |
| 20 | +8 to +21 | 0 to +21 | +7 to +28 | +20 to +53 |

With uniform draws, the share of pairs with interference (the pin needs a
press):

| Hole | d 2–3 | d 4–6 | d 8–10 | d 12–16 | d 20 |
|---|---|---|---|---|---|
| H7 | 50 % | 67 % | 70 % | 70 % | 69 % |
| G7 | 30 % | 33 % | 37 % | 36 % | 36 % |
| F8 | 2.3 % | 1.4 % | 1.0 % | 0.7 % | 0.1 % |

H7 is the seat a dowel pin is pressed into; F8 is the class to use when the
pin must go in by hand. Real production runs cluster around the middle of
their band, which makes interference with G7 rarer than the table says.

The hole's entry has a 45° chamfer, drawn across 0.2 to 0.4 mm (dowel hole
design guides), so a pin with interference stops where that chamfer ends,
0.2 to 0.4 mm below the block's top.

The collision keeps the micrometres. The pin is one convex hull of 256 sides
on its drawn circle (inside it by at most 0.008 % of the radius). The block
is 24 convex sectors around the hole, each with one flat inner face touching
the hole's drawn circle, so the hole is never narrower than drawn (a sector
whose inner side passed through more points would cut a chord across the
hole: 0.6 % of its radius at 24 sectors). MuJoCo resolves the difference:
in `pin_in_block`, every pin with clearance dropped through to the floor and
every pin with interference stopped at the hole's entry, for every diameter
from 2 to 20 mm and every class (the closest pairs seen: +0.2 µm, in; −0.3
µm, stopped).

Two limits. A rigid body cannot be pressed in: a pin with interference stays
at the entry, where a real one would go in under a press. And Bullet
(Blender) resolves the fit to about a micrometre only. The add-on takes a
tenth of the contact offset an asset asks for as Bullet's collision margin;
pins and blocks ask for 1 µm, so the margin (0.1 µm) stays far below the
fit (with a margin of 10 µm, wider than the fit, pins with clearance stuck). Even so, a pin with interference
sometimes stops at the entry and sometimes goes in, and one with less than
a micrometre of clearance may stick: `blender-test` judges the pairs with at
least 1 µm of clearance and lists the others as skipped.

## NIST task board pegs

The round and rectangular pegs of the NIST Assembly Task Board 1 are
generated at the sizes NVIDIA's Factory and IndustReal simulate, and their
tolerances come from the stock parts those sizes are: Factory gives each peg
twice, "tight" and "loose", and the two are the limits of g6 for a round
peg (8 mm: 7.986 to 7.995) and of h9 by h11 for a rectangular one (8 x 7:
7.964 to 8 by 6.910 to 7), the classes of a ground rod (Misumi RGOCG) and
of parallel key steel (JIS B 1301). Each peg draws its sizes uniformly across
those classes; a rectangular peg also draws the chamfer of its long edges
within the key table's range, and keeps its ends square, as cut. A round
peg is chamfered C0.5 at both ends. Both are 50 mm long.

A hole has one size, Factory's, and is blind: 23 mm deep in a 40 x 40 x 28 mm
block, as IndustReal's. The clearance per side, in µm:

| Peg | Round | Rectangular (narrowest side) |
|---|---|---|
| 4 | 52 to 56 | 55 to 70 |
| 8 | 52.5 to 57 | 67 to 90.2 |
| 12 | 103 to 108.5 | 68.7 to 110.4 |
| 16 | 253 to 258.5 | 78.8 to 123.8 |

Every peg goes in, so the check is that the collision keeps the hole open and
the peg straight: a round peg's hull has 256 sides on its drawn circle, the
block is a floor and 24 sectors tangent to the hole's circle, or a floor
and four slabs on the rectangle's sides. A rectangular peg keeps its yaw
within the hole's play (0.6° to 1.9°, from the drawn sizes), and one turned
by 10° cannot enter. MuJoCo and Blender pass every case; the pegs and holes
ask for contacts from 10 µm, which leaves Bullet's margin (1 µm) far below
the clearance.

