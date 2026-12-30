# Usage in depth

Every option of `quincaillerie generate` and the catalogue of sizes, pin diameters and cell formats.

Part of the [Quincaillerie](../README.md) documentation.

## Options of `quincaillerie generate`

The same options, with the aspects and examples, are in `quincaillerie generate --help`;
`quincaillerie list` shows the sizes and their lengths, pin diameters, cell formats and finishes.

| Option | Default | Effect |
|---|---|---|
| `KIND KEY` | | `screw`, `bolt`, `cap_screw`, `nut`, `washer` and a size (`M3`…`M12`, `M16`, `M20`); `pin`, `pin_block` and a diameter in mm (`2`, `3`, `4`, `5`, `6`, `8`, `10`, `12`, `16`, `20`); `peg`, `peg_hole` and a peg (`round_4`, `round_8`, `round_12`, `round_16`, `rect_4`, `rect_8`, `rect_12`, `rect_16`); `cell`, `holder` and a format (`AA`, `18650`, `9V`, `CR2032`…); or `all` |
| `--length L` | per size (M8: 30 for a screw, 50 for a bolt) | screw length in mm, from 2 pitches to 200 mm; bolt length within its size's ISO 4014 range (M8: 40 to 80 mm); cap screw length within its ISO 4762 range (M8: 12 to 80 mm, threaded to the head up to 35 mm); pin length among the ISO 8734 lengths its diameter is made in (6 mm: 14 to 60 mm), see `quincaillerie list` |
| `--hole-class` | `F8` | the hole of a pin's block, ISO 286: `H7` (the seat dowel pins are pressed into: about two in three m6 pins have interference), `G7` (about one in three), `F8` (nearly every pin slides in), see [Dowel pins](physics.md#dowel-pins) |
| `--property-class` | 12.9 | a cap screw's property class, `8.8`, `10.9` or `12.9`: 12.9 is threaded 5g6g, the others 6g; it also sets the socket's largest across flats |
| `--with KINDS` | | related elements: `nut,washer` (screw, bolt, cap screw), `screw`, `bolt` or `cap_screw` with `washer` (nut), `pin_block` (pin), `pin` (pin_block), `peg_hole` (peg), `peg` (peg_hole), `holder` (cell), `cell` (holder) |
| `--count N` | 1 | distinct instances of each part, each with its own drawn variation, all in the scene |
| `--defect-rate R` | 0.15 | share of instances with a defect |
| `--thread-play` | `class` | thread clearance: `class` (drawn in the 6g / 6H fit), `middle` (the middle of the fit for every instance, whatever the seed) or `legacy` (the range used before the fit classes: 1.6–8 % of the pitch), see [Thread fit](physics.md#thread-fit) |
| `--no-vary ASPECTS` | | aspects that stay nominal, comma-separated, the others unchanged: `tolerance`, `defect`, `wear`, `physics` ([Variation](variation.md)) |
| `--nominal` | | no variation: the reference part (`--count` copies in the scene) |
| `--detail` | `normal` | visual mesh resolution, `low`, `normal` or `high` (1.4, 3.4 and 7.5 MB for an M8 × 30 screw) |
| `--collider` | `thread` | collision of the fasteners: `thread` (the helix in convex pieces: nuts screw on, crushed threads jam) or `simple` (the envelope alone: 4 pieces for a screw, 5 for a bolt, 9 for a cap screw (10 with a plain shank), 12 for a nut, 8 for a washer), see [Simple colliders](physics.md#simple-colliders) |
| `--finish F` | `zinc_clear`, `steel_plain` | finish of every part: by default `zinc_clear` for fasteners, `steel_plain` (bright steel) for pins and blocks (all six are in every file's variant set) |
| `--no-physics` | | no rigid bodies, colliders, joints or physics scene |
| `--engines LIST` | `physx,omniphysics,newton` | engine layers written beside each file with physics, comma-separated, or `none`; Quincaillerie writes the PhysX and Newton ones, see [Newton layer](openusd.md#newton-layer) |
| `--usdz` / `primvaria_contract.usdz.package(file)` | off | also write the scene (or, with `--no-scene`, each asset) as one `.usdz` package: the file as root layer, the textures and files it references inside, its engine layers beside it in the package (`<name>.usdz[<name>_newton.usda]`); the pack's tables do not list packages |
| `--simready --author NAME --license ID` | off | also export each distinct asset of the pack alone in NVIDIA's SimReady layout (profile Robotics-Prop 5.0.0, the asset check of Isaac Sim) in `<out>/simready/<asset>/`: the asset at the origin, its textures, metadata `<asset>.json` (author, licence, category and Wikidata code, mass, extents), a thumbnail; refused without author and licence, which the export does not invent (each part, related elements included) |
| `--no-scene` | | assets and materials only |
| `--seed S` | 1 | the same seed and options give the same parts |
| `--out DIR` | `output` | output root folder: the set is written in `DIR/<set>`, named after its first part (`ISO4017_M8x30`); a second run there replaces it |

## Catalogue

| Part | Sizes or formats | Mass (g) | Collision |
|---|---|---|---|
| Hex head screw, ISO 4017 (threaded to the head) | M3 to M12, M16, M20, any length | M3×12: 0.89 · M8×30: 15.4 · M12×40: 45.1 · M20×65: 210 | core + head + bearing face + fillet + ≈ 800 thread pieces |
| Socket head cap screw, ISO 4762 (plain head, classes 8.8, 10.9, 12.9) | M3 to M12, M16, M20, the lengths of each size's table (M3: 5 to 30 mm, M20: 30 to 150 mm); threaded to the head up to a length per size, a plain shank beyond | M8×30: 16.3 · M8×60: 27.7 · M16×55: 115 | core + head under the socket + six walls around it (a hex key goes in) + fillet + thread pieces |
| Hex head bolt, ISO 4014 (plain shank under the head) | M3 to M12, M16, M20, the lengths of each size's table (M3: 20 to 30 mm, M20: 80 to 120 mm) | M3×25: 1.56 · M8×50: 23.4 · M12×70: 71.9 · M16×90: 168 | plain shank + core + head + bearing face + fillet + thread pieces over the threaded part |
| Hex nut, ISO 4032 | M3 to M12, M16, M20 | M3: 0.38 · M8: 5.55 · M12: 15.7 · M16: 37.7 · M20: 71.8 | ≈ 200 pieces (ridge + ring sectors) |
| Plain washer, ISO 7089 | M3 to M12, M16, M20 | M3: 0.12 · M8: 1.81 · M12: 6.19 · M20: 17.0 | 24 ring sectors, their inner faces on the bore's circle |
| Dowel pin, ISO 8734 (hardened, m6; chamfered end, crowned end of radius d over about d / 10, DIN 6325) | 2, 3, 4, 5, 6, 8, 10, 12, 16, 20 mm, the lengths of each diameter's table (2 mm: 5 to 20, 20 mm: 50 to 100); default 3 × d | 2×6: 0.14 · 6×18: 3.89 · 10×30: 18.0 · 20×60: 144 | one convex hull of its drawn size |
| Pin block (4 d square, 1.5 d thick, one reamed through hole, H7, G7 or F8, with a 45° entry chamfer of 0.2 to 0.4 mm) | the same diameters | 2: 1.4 · 6: 38.7 · 10: 179 · 20: 1433 | 24 ring sectors, their inner faces on the hole's circle |
| NIST task board peg, round (a ground g6 rod, Misumi RGOCG; C0.5 at both ends) | 4, 8, 12, 16 mm, 50 mm long (±0.3) | 4: 4.88 · 8: 19.6 · 16: 78.6 | one convex hull of its drawn size |
| NIST task board peg, rectangular (parallel key steel, JIS B 1301: width h9, thickness h11; long edges chamfered, ends square) | 4 x 4, 8 x 7, 12 x 8, 16 x 10 mm, 50 mm long (0 / -0.25) | 4: 6.18 · 8: 21.7 · 16: 62.1 | one convex hull of its drawn size |
| Peg hole (40 x 40 x 28 mm steel block, the hole blind and 23 mm deep, IndustReal; one size per peg, Factory's: 4.1, 8.1, 12.2, 16.5 mm round, 4.11 x 4.11 to 16.2182 x 10.1576 mm rectangular) | the same pegs | 313 to 349 | a floor and 24 sectors around a round hole, a floor and four slabs around a rectangular one |
| Cylindrical cell + cradle | AAA, AA, C, D, CR123A, 18650, 21700 | 11.5 to 139 (typical, [sources](sources.md)) | can + button cylinders; holder: boxes, spring plate on a prismatic joint |
| 9 V block + keyed holder | 9V (6LR61) | 45.6 | box + two snap cylinders; terminal slots sized to the snaps |
| Coin / button cell + clip | CR2032, LR44 | 3.0, 1.9 | can + cap cylinders; clip on a revolute joint |

Fastener, pin and peg dimensions (across flats, head height, nut height, washer
diameters, pitch, pin chamfer and lengths, ISO 286 limits, the pegs' sizes) are the values
found in public tables; the ISO
standards themselves were not consulted, and the files say `dimensionsStatus
= nominal`. Cell dimensions are the nominal IEC sizes; masses and contact
forces are typical orders of magnitude. The labels on the cells are generic
("QUINCAILLERIE synthetic test cell"), no brand.

![Dowel pins of 3, 5, 8, 12 and 20 mm standing in their blocks (black oxide), the same pins lying in front, rendered in Blender](https://raw.githubusercontent.com/drscaon/quincaillerie/main/docs/images/dowels.jpg)

*Dowel pins (ISO 8734) of 3, 5, 8, 12 and 20 mm, each standing in its block's
F8 hole, half inside, and the same pins lying in front, rendered in Blender.*

![NIST task board pegs: round pegs of 4, 8, 12 and 16 mm at the back and rectangular pegs in the middle row, each standing in its blind hole (black oxide blocks), the same eight pegs lying in front, rendered in Blender](https://raw.githubusercontent.com/drscaon/quincaillerie/main/docs/images/pegs.jpg)

*The NIST task board pegs: round pegs of 4, 8, 12 and 16 mm at the back and
rectangular pegs of 4 x 4, 8 x 7, 12 x 8 and 16 x 10 mm in the middle row,
each standing on the floor of its blind hole, 23 mm deep, and the same pegs
lying in front, rendered in Blender.*

![Cells and their holders, rendered in Blender](https://raw.githubusercontent.com/drscaon/quincaillerie/main/docs/images/cells.jpg)

*Every cell format, and AA, 18650, 9 V and CR2032 cells seated in their
holders (spring compressed, clip lifted), rendered in Blender.*
