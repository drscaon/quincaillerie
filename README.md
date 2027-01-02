<h1 align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/drscaon/quincaillerie/main/docs/images/logo-3d-dark.png">
    <img alt="Quincaillerie" src="https://raw.githubusercontent.com/drscaon/quincaillerie/main/docs/images/logo-3d.png" width="701">
  </picture>
</h1>

<p align="center"><strong>Standard hardware assets generator for Physical AI.</strong></p>

<p align="center">
  <a href="https://github.com/drscaon/quincaillerie/actions/workflows/ci.yml"><img alt="CI" src="https://github.com/drscaon/quincaillerie/actions/workflows/ci.yml/badge.svg"></a>
  <a href="https://pypi.org/project/quincaillerie/"><img alt="PyPI" src="https://img.shields.io/pypi/v/quincaillerie"></a>
  <a href="https://colab.research.google.com/github/drscaon/primvaria/blob/main/notebooks/try_quincaillerie.ipynb"><img alt="Open in Colab" src="https://colab.research.google.com/assets/colab-badge.svg"></a>
  <img alt="Python 3.11 to 3.14" src="https://img.shields.io/badge/python-3.11%20to%203.14-3776AB">
  <img alt="License: MIT" src="https://img.shields.io/badge/license-MIT-green">
  <a href="https://primvaria.com"><img alt="Part of Primvaria" src="https://img.shields.io/badge/suite-Primvaria-0f6e74"></a>
</p>

Quincaillerie (French for *hardware*, the nuts and bolts kind) generates
metric **screws, nuts and washers with modelled threads**, and **battery
cells with the holders they go in**, and exports them to **OpenUSD** as
physics-ready assets: rigid bodies with real masses and inertias, convex
collision pieces that follow the thread's helix, and holders whose spring or
clip is a `UsdPhysics` joint with a drive. A nut screws onto its screw, one
pitch per turn; a cell pushed into its holder compresses the spring with the
force it was designed for, and a 9 V battery put in backwards does not fit.

**No two parts are the same.** A real box of M8 screws is not one screw a
hundred times: some threads fit tighter than others, a few are damaged, some
are rusty or oily, springs get tired. Quincaillerie draws every instance from
those distributions: tolerances, defects, wear and physics, each with its
own random stream, and writes what it drew into the file and into a CSV, as
ground truth. The variation is not paint: a crushed thread really stops a
nut, a tired spring really presses less, a rusty screw really has more
friction.

The assets are checked in **MuJoCo** and in **Blender**: dropped on a floor,
assembled, screwed, inserted, without coming apart. They also run in
**Isaac Lab**, a different part in each environment, and in **PhysX**, the
engine of Isaac Sim, where nuts turn on their screws and pegs enter their
holes. A Blender add-on sets the rigid bodies and constraints up by itself
when a file is imported, so that pressing Play just works.

It is built for **Physical AI**: robots that assemble, sort, screw and swap
batteries are trained and tested in simulation, and they need small parts with
exact geometry and physics, not a cylinder named "bolt". Everything can run on
CPU. Quincaillerie is part of [**Primvaria**](https://primvaria.com), with
[Granulaire](https://github.com/drscaon/granulaire) (granular assets),
[Maillage](https://github.com/drscaon/maillage) (textiles) and
[Filaire](https://github.com/drscaon/filaire) (cables), and follows the same
approach: distributions instead of one shape, measured outputs, honest limits.

![Screws, washers and nuts M3 to M20 in six finishes, with socket head cap screws and a bolt with its plain shank in front, rendered in Blender](https://raw.githubusercontent.com/drscaon/quincaillerie/main/docs/images/fasteners.jpg)

*ISO 4017 screws, ISO 7089 washers and ISO 4032 nuts, M3 to M20, in the six
finishes of the material library. The nuts sit on the thread at the height
their rotation gives them; the loose parts in front were dropped in MuJoCo
and rest where they fell. Imported from the OpenUSD files into Blender and
rendered with Cycles.*

> [!TIP]
> If Quincaillerie is useful to you, please ⭐ star the repository. Stars show me
> what people actually need, so I can decide which features to develop next.

## Every instance is different

<!-- carousel: start -->
| | |
|---|---|
| ![Ten drawn instances of an M10 cap screw, nut and washer, eight AA cells, three 9V blocks, two NIST task board pegs and a dowel pin in their blocks, and six dowel pins: each part a distinct file, with its own wear, defects and, invisible here, its own fit, density, friction and spring](https://raw.githubusercontent.com/drscaon/quincaillerie/main/docs/images/variation.jpg) | ![Rust 0, 0.3, 0.6 and 0.9 (left to right) on clear zinc, yellow zinc, black oxide and plain steel (top to bottom): stainless and brass never rust](https://raw.githubusercontent.com/drscaon/quincaillerie/main/docs/images/variants/rust.jpg) |
| ![The five wear states, new, used, oily, dirty and rusty (left to right), on stainless (back) and clear zinc (front) cap screws and nuts: the same draws, but stainless does not rust](https://raw.githubusercontent.com/drscaon/quincaillerie/main/docs/images/variants/wear.jpg) | ![AA cells, label wear and grime from none to the most drawn: scuffs, fading and dirt on the printed wrapper](https://raw.githubusercontent.com/drscaon/quincaillerie/main/docs/images/variants/labels.jpg) |
<!-- carousel: end -->

*Each slide is rendered in Blender from files Quincaillerie wrote. The first
is what `generate --count 10` draws; the others set one aspect at a time
(`scripts/readme_images.py`). Defects, a different thread fit, alloy density,
friction and spring are also drawn, but show little or not at all in a
picture.*

| Aspect | Fasteners | Cells | Holders |
|---|---|---|---|
| **tolerance** | thread clearance per side within the fit class: 6g for screws, 6H for nuts (at M8: 0.015–0.075 mm and 0.015–0.080 mm, see [Thread fit](https://github.com/drscaon/quincaillerie/blob/main/docs/physics.md#thread-fit)), across flats, head and nut height, length | diameter and length under nominal, within the IEC bands | side play of the cradle (0–0.6 mm) |
| **defect** (`--defect-rate`, 15 %) | crushed thread (crests pushed sideways over 40–140°: jams a nut), bent shank (0.8–3°), burr at the tip; oval or crushed nut; dished washer | dented can, corroded terminal (crust) | |
| **wear** | new, used, oily, rusty, dirty: rust, oil, grime and scratches baked into the instance's own textures; an oily part takes its finish's lubricated friction class, rust and dirt raise its friction | scuffed and faded label, grime | grey or black ABS |
| **physics** | density of the alloy (brass and stainless are solid alloys, the rest plated steel), friction across its finish's VDI 2230 class (zinc 0.14–0.24 dry, black oxide and oiled parts 0.08–0.16, stainless 0.30–0.45 dry) | mass ±3 %, friction | spring stiffness ±8 %, tired springs (preload down to 70 %), clip torque ±10 %, friction |

Each aspect has its own random stream: `--no-vary wear` keeps the same
tolerances and defects with clean parts; the same seed gives the same parts.
Everything drawn is in `instances.csv` and in each file as
`primvaria:variation:*` attributes; the clean finishes stay available in
the `finish` variant set of a worn part. `--nominal` gives the reference part.

![The same nut driven onto a sound M12 screw and onto one with crushed threads](https://raw.githubusercontent.com/drscaon/quincaillerie/main/docs/images/jam.gif)

*The defects are physical. The same nut, the same light torque (a hand on a
nut driver), simulated in MuJoCo from the files: it runs down the sound
screw (left) and stops at the crushed thread of the other (right).
`quincaillerie sim-test --defects` checks this for every crushed screw of a
batch.*

Only crushed threads jam a nut: one screw in three with a defect, so the jam
rate is a third of `--defect-rate` (5 % at the default 15 %). Measured on 40
screws: [Defect rate and jam rate](https://github.com/drscaon/quincaillerie/blob/main/docs/jam-rate.md).

## The physics, in motion

| Dropped in Blender | Screwed in MuJoCo | Inserted in MuJoCo |
|---|---|---|
| ![Assemblies and parts dropped on the floor in Blender](https://raw.githubusercontent.com/drscaon/quincaillerie/main/docs/images/drop.gif) | ![A nut driven down an M10 screw](https://raw.githubusercontent.com/drscaon/quincaillerie/main/docs/images/screwing.gif) | ![An AA cell and a CR2032 pushed into their holders](https://raw.githubusercontent.com/drscaon/quincaillerie/main/docs/images/insertion.gif) |
| Two screw + washer + nut assemblies, an AA cell in its holder and loose parts, imported with File > Import > USD (add-on enabled) and dropped: Blender's rigid bodies, nothing set by hand. The nuts stay on their threads, the cell stays in its holder. | A nut driven by a torque on an M10 screw: it advances 1.5 mm per turn on the modelled thread, the washer waits below. | An AA cell and a CR2032 carried into their holders and released: the spring plate slides back and the coil compresses, the clip lifts and holds the coin cell. |

All three are rendered in Blender (Cycles) from the generated OpenUSD files:
[`scripts/physics_gifs.py`](https://github.com/drscaon/quincaillerie/blob/main/scripts/physics_gifs.py).

## What it does

- **Fasteners**, metric coarse thread, M3 to M12, M16 and M20: hex head screws (ISO 4017,
  fully threaded, any length), hex head bolts (ISO 4014, a plain shank under
  the head, the lengths of each size's table), hex nuts (ISO 4032), plain
  washers (ISO 7089), and socket head cap screws (ISO 4762, classes 8.8,
  10.9 and 12.9, the last threaded 5g6g), whose hex socket a hex key really
  goes into. Under the head, a bearing face and a fillet drawn within the
  tables' limits; a plain shank (its diameter, and where the thread starts)
  too, on bolts and long cap screws.
  The visual mesh carries the ISO 68-1 thread profile; the collision is a
  core plus one convex piece per 10° of helix (≈ 800 per screw, 200
  per nut) with 0.05 mm of radial clearance, so a nut really screws on.
  Six finishes as a variant set: clear and yellow zinc, black oxide,
  stainless A2, plain steel, brass.
- **Dowel pins and their blocks**: hardened dowel pins (ISO 8734, m6), 2 to
  20 mm, chamfered at one end and crowned at the other, and a steel block with
  one reamed hole, H7, G7 or F8 (ISO 286). Pin and hole are drawn in their
  classes, so the fit of each pair is known to the micrometre: in MuJoCo a pin
  with clearance drops into its hole and one with interference stops at the
  entry, as it would without a press.

  ![Dowel pins of 3, 5, 8, 12 and 20 mm standing in their blocks, the same pins lying in front, rendered in Blender](https://raw.githubusercontent.com/drscaon/quincaillerie/main/docs/images/dowels.jpg)
- **NIST task board pegs**: the round and rectangular pegs of the NIST
  Assembly Task Board 1 (4, 8, 12 and 16 mm) and their blind holes, at the
  sizes NVIDIA's Factory and IndustReal simulate. The pegs are stock parts,
  drawn in their classes: a g6 rod chamfered C0.5, parallel key steel (h9 x
  h11) with chamfered edges. In MuJoCo and Blender every peg drops to its
  hole's floor, and a rectangular peg turned by 10° stays on top.

  ![NIST task board pegs: round pegs of 4, 8, 12 and 16 mm at the back and rectangular pegs in the middle row, each standing in its blind hole (black oxide blocks), the same eight pegs lying in front, rendered in Blender](https://raw.githubusercontent.com/drscaon/quincaillerie/main/docs/images/pegs.jpg)
- **Cells and holders**: AAA, AA, C, D, CR123A, 18650, 21700 in cradles with
  a coil spring; the 9 V block in a holder whose terminal slots are keyed;
  CR2032 and LR44 under a hinged leaf-spring clip. The spring stiffness and
  wire come from the contact force and preload (k = G d⁴ / 8 D³ n); the clip
  torsion from the force at its lever arm.
- **Variation**: `--count N` distinct instances of each part, with drawn
  tolerances, defects, wear and physics (see above), and their ground truth.
- **Related elements** on request (`--with`): a screw with its nut and
  washer, a pin with its block, a peg with its hole, a cell with its holder, and a scene with every instance resting on
  a floor, plus the assemblies (made of instances without defects).
- **OpenUSD**: one file per part, one rigid body per moving part with *one*
  visual mesh (so every DCC imports one object per body), mass, centre of
  mass and principal inertia, convex collision shapes, physics materials,
  joints with drives, mate frames (thread axis, drive, terminals, cell seat).
  The files hold nothing specific to an engine: what only PhysX (Isaac Sim) or
  Newton reads is a layer over each file, `<file>_physx.usda` and
  `<file>_newton.usda`. A shared material
  library in UsdPreviewSurface and MaterialX.
- **Checks** (`quincaillerie sim-test`, `quincaillerie blender-test`): the
  same scenes, read back from the files, in MuJoCo and in Blender.
- **A Blender add-on** (`quincaillerie blender-addon`): rigid bodies and
  constraints set up on every USD import.
- `--no-physics` for visual-only assets.

## Engines

Every file is OpenUSD with standard `UsdPhysics` schemas. Where each engine
stands, as on the [Primvaria engine matrix](https://primvaria.com/#engines):

| Engine | Status |
|---|---|
| OpenUSD validators (`usdchecker`) | **tested**: every part of the catalogue and varied instances, in CI |
| Blender | **tested**: drop and assemblies through the add-on (`quincaillerie blender-test`) |
| MuJoCo | **tested**: drop, screwing, jammed threads, insertion (`quincaillerie sim-test`) |
| PhysX, the engine of Isaac Sim | **tested** in the open-source PhysX SDK, on CPU: nuts turn on their screws, pegs and dowel pins enter their holes, batteries sit in their holders ([report](https://github.com/drscaon/primvaria/blob/main/docs/trials/physx-sdk-cpu.md)). Isaac Sim itself is not run yet |
| Isaac Lab, with Newton | **tested** on CPU, without Isaac Sim: a different part in each environment ([how to](https://primvaria.com/isaaclab/)). In the same solver, at 1 ms steps, screwing, pegs, pins and seated batteries |

## Installation

From PyPI:

```bash
pip install "quincaillerie[sim]"
```

From a clone, for development:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[sim]"            # add ",dev" for tests and linting, ",materialx" for the .mtlx file
```

Requires Python 3.11 to 3.14 (3.15 waits for `usd-core` wheels). Dependencies: NumPy, SciPy, Pillow and the OpenUSD
bindings (`usd-core` 26.5+); MuJoCo for the checks. The Blender checks need Blender
as a Python module (`pip install bpy`, Python 3.13) or a Blender executable.

Earlier `usd-core` wheels generate the same files, but their OpenUSD
validators do not load (25.5 ships without the validator
libraries, 25.8 and 25.11 without the UsdPreviewSurface definitions), and CI
tests both 26.5 and the newest release.

## Usage

```bash
quincaillerie list                                          # sizes, formats, finishes
quincaillerie generate screw M8 --length 30 --with nut,washer --count 10 --defect-rate 0.3
quincaillerie generate cell 18650 --with holder --count 5
quincaillerie generate screw M6 --count 10 --no-vary wear   # clean parts, varied fits and defects
quincaillerie generate bolt M10 --length 60 --with nut      # ISO 4014: plain shank, then the thread
quincaillerie generate cap_screw M6 --property-class 10.9   # ISO 4762, hex socket, 6g thread
quincaillerie generate nut M10 --nominal                    # the reference part
quincaillerie generate holder 9V --with cell --no-physics   # visuals only
quincaillerie generate all --nominal                        # the whole catalogue (101 assets)
quincaillerie sim-test output/ISO4017_M8x30 --defects       # MuJoCo checks (+ crushed threads jam), about 3 minutes
quincaillerie blender-test output/ISO4017_M8x30             # the same in Blender
quincaillerie blender-addon                                 # quincaillerie_physics.zip
```

`python -m quincaillerie ...` works too. From Python:

```python
from quincaillerie import generate, resolve

parts = resolve("screw", "M6", length=25, with_=["nut", "washer"])
generate(parts, "output", count=10, defect_rate=0.2)  # -> output/ISO4017_M6x25/
# clean, undamaged, varied fits -> output/ISO4017_M6x25_clean/
generate(parts, "output", "ISO4017_M6x25_clean", count=10, vary=("tolerance", "physics"))
```

Four short scripts in [`examples/`](https://github.com/drscaon/quincaillerie/tree/main/examples)
show the rest, each explained by its own comments: a first pack and its
ground truth, one aspect switched off, reading the files with OpenUSD alone,
and a nut screwed on in MuJoCo.

## Outputs (under `output/<set>/`)

| File | Content |
|---|---|
| `assets/*.usdc`, `assets/*.usda` | one file per instance, `ISO4017_M8x30_007.usdc` (Blender: File > Import > USD) |
| `materials/` | `quincaillerie_materials.usda` (UsdPreviewSurface + MaterialX), `.mtlx`, textures; `instances/`: the baked textures of worn instances |
| `scene.usda` | every instance on the shared ground (see below), plus the assemblies |
| `assets/*_physx.usda`, `scene_physx.usda` | the same files with the PhysX settings (Isaac Sim): a layer over each file, to open instead of it, see [PhysX layer](https://github.com/drscaon/quincaillerie/blob/main/docs/openusd.md#physx-layer) |
| `assets/*_newton.usda`, `scene_newton.usda` | the same with what Newton needs: contact gaps, holders as articulations, see [Newton layer](https://github.com/drscaon/quincaillerie/blob/main/docs/openusd.md#newton-layer) |
| `instances.csv` | one row per instance, read back from the files: its identity, its classes (the [semantic labels](https://github.com/drscaon/quincaillerie/blob/main/docs/openusd.md) renderers turn into segmentation masks), **every drawn value** (`variation:<name>`) and **every measured value** (`measured:<name>`), then its kind, size or format: the ground truth |
| `manifest.json` | what the pack is (contract, generator, version, preset, seed, aspects, files) and its summary: counts by kind and by defect, the options used |
| `sim_test/` | test scenes and reports (`sim-test`, `blender-test`) |

## Versions

From 1.0 on, the same version, preset, seed and options give the same drawn and
measured values on Linux, macOS and Windows and on every supported Python. A
release that changes them for an existing preset and seed raises the major
version, so `pip install "quincaillerie>=1,<2"` keeps an evaluation comparable. The
version is written in every file (`primvaria:version`) and in the pack's
`manifest.json`. What is promised and what is not:
[Stability](https://github.com/drscaon/primvaria/blob/main/docs/stability.md).

## Limits

The short version; the full list is in [Limits and roadmap](https://github.com/drscaon/quincaillerie/blob/main/docs/limits.md).

- Dimensions are nominal, from public tables; variation ranges are plausible
  orders of magnitude, **not measured distributions**.
- A thread is about 1000 convex pieces: exact enough to screw, heavy for
  large scenes. `--collider simple` is light, but then nothing screws or jams.
- Holders are generic designs, with no electrical contact model.
- Wear, rust, oil, dirt and defects are drawn per instance when the asset is
  generated: each part comes already worn differently, and stays as it is.
  Nothing wears further during a simulation.
- Checked in MuJoCo, Isaac Lab, the open-source PhysX SDK and Blender; **Isaac Sim itself is not run yet**.

## Development

```bash
git clone https://github.com/drscaon/quincaillerie.git && cd quincaillerie
pip install -e ".[dev]"
pytest
```

Conventions and continuous integration: [Development](https://github.com/drscaon/quincaillerie/blob/main/docs/development.md).

## Documentation

| Page | What it holds |
|---|---|
| [Usage in depth](https://github.com/drscaon/quincaillerie/blob/main/docs/usage.md) | Every option of `quincaillerie generate` and the catalogue of sizes and cell formats. |
| [OpenUSD layout and contract](https://github.com/drscaon/quincaillerie/blob/main/docs/openusd.md) | How a part is laid out in its file, the ground and physics scene, OpenUSD compliance, and what the Primvaria contract writes on every instance. |
| [What each instance draws](https://github.com/drscaon/quincaillerie/blob/main/docs/variation.md) | Every drawn value, part by part: its range or distribution, checked by a test against what the generator really draws. |
| [Sources of the physical values](https://github.com/drscaon/quincaillerie/blob/main/docs/sources.md) | Where every dimension, tolerance, mass, density and friction comes from (public tables of standard parts, datasheets, handbooks), or why it is an estimate; checked by a test, with the instances drawn around them. Standards are used for their numbers only: [How the suite uses standards](https://github.com/drscaon/primvaria/blob/main/docs/standards.md). |
| [Physics: fits, colliders and checks](https://github.com/drscaon/quincaillerie/blob/main/docs/physics.md) | The thread fit classes, thread and simple colliders, the Blender add-on, and the MuJoCo and Blender checks with their results. |
| [Defect rate and jam rate](https://github.com/drscaon/quincaillerie/blob/main/docs/jam-rate.md) | Which defects stop a nut, measured on 40 screws in MuJoCo, and the resulting curve. |
| [Limits and roadmap](https://github.com/drscaon/quincaillerie/blob/main/docs/limits.md) | Everything Quincaillerie does not do or has not verified, stated plainly, and what comes next. |
| [Development](https://github.com/drscaon/quincaillerie/blob/main/docs/development.md) | Branch and release conventions, how the README images are made, continuous integration. |

## License

[MIT](https://github.com/drscaon/quincaillerie/blob/main/LICENSE) © 2026 Daniel Régis Sarmento Caon

The licence covers the code. What you generate with it is yours, for any use.

The wordmark is set in Archivo (SIL Open Font License 1.1), outlined into
paths, so it displays without the font installed.

---

Quincaillerie is part of [**Primvaria**](https://primvaria.com), physics-ready variability for Physical AI, in OpenUSD: `pip install primvaria` installs the whole suite ([source](https://github.com/drscaon/primvaria)).
