# Defect rate and jam rate

How often does a nut jam on a screw, as a function of `--defect-rate`? Measured in MuJoCo 4.2.0
on M6 × 16 screws (6g fit, low detail), with one sound, nominal nut driven with a light torque.
Data: [`jam_experiment.json`](jam_experiment.json); script:
[`scripts/jam_experiment.py`](../scripts/jam_experiment.py) (about half an hour on 2 CPU cores).
First measured on 13 November 2026 with MuJoCo 4.0.1, again on 30 December: the same result.

## What each defect does to a nut

| Screw | Screws tested | Result |
|---|---|---|
| sound, fit drawn in 6g | 10 | 0 jam: the nut runs head to tip, 9.28–9.83 mm (nominal screw: 9.72 mm) |
| crushed thread | 11 | **11 jam**: driven into the damaged zone, the nut stops after 0.87–2.10 mm, against 2.9–3.0 mm on a sound screw |
| bent shank (0.8–3°) | 7 | 0 jam: 9.44–9.90 mm, as on a sound screw. Over the height of a nut the bend is smaller than the play of the fit |
| burr at the tip | 12 | 0 jam along the thread; the nut is held 0.2 to 1.6 mm short of the tip (8.08–9.08 mm) |

So only a crushed thread jams a nut on the thread. A burr keeps the nut from passing the tip,
which matters for starting or removing a nut, not for running it; the margin to a sound screw is
small (0.2 mm between the worst sound screw and the best burr), so it is reported, not counted.

## The curve

A screw draws a defect with probability `--defect-rate`, and the defect is a crushed thread one
time in three (the other two: bent, burr). Every crushed thread that was tested jammed and no
other screw did, so:

```
jam rate = defect rate / 3
```

| `--defect-rate` | 0 | 0.15 (default) | 0.25 | 0.5 | 0.75 | 1 |
|---|---|---|---|---|---|---|
| screws that jam a nut | 0 % | 5 % | 8 % | 17 % | 25 % | 33 % |

Measured at the two ends: 0 of 10 at rate 0, 11 of 30 (37 %) at rate 1.

## What protects it

- `tests/test_jam_rate.py`: the share of crushed threads the sampler draws grows with the defect
  rate and stays near a third of it; the stored experiment still says what this page says.
- CI, on every push: every crushed thread of a varied M8 batch must jam a nut that runs freely
  on a sound screw (`quincaillerie sim-test --defects`).

## Limits

The curve is measured on one size (M6 × 16), one nut, one torque (a light hand on a nut driver),
rigid parts: a real nut driven with a wrench would deform or cut through a crushed crest. On the
other sizes the crushed thread alone was tried: one hex screw, one bolt and one cap screw of each
size from M3 to M20, each crushed at a random place, and all 27 stop the nut. Nuts with defects
(crushed thread, oval) were not part of this experiment.
