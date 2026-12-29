# Sources of the physical values

Every value of Quincaillerie that describes the real world (a dimension and
its tolerance, a mass, a voltage, a density, a friction, a stiffness) names
its source below: a public table of a standard, a manufacturer's datasheet,
an engineering handbook, or, where none was found, an estimate with what it
rests on. Where a source gives a range, the value lies within it, and so does
every instance the generator draws around it (`tests/test_sources.py`).

The standards themselves (ISO 4017, ISO 4032, ISO 7089, ISO 965-1, ISO 8734,
ISO 286, JIS B 1301, IEC 60086-2) were not consulted: the values come from the public tables and
datasheets listed, which reproduce them. A cell's nominal size is the
datasheet's maximum, as its industry standard dimensions give it; instances
are drawn down to the datasheet's minimum.

The pegs and holes of the NIST task board take the sizes NVIDIA's Factory and
IndustReal simulate (their asset tables, BSD-licensed, values only), and
their tolerances from the stock parts those sizes match: a g6 rod (Misumi
RGOCG) and parallel key steel (Misumi KET, JIS B 1301).

The table is written from `quincaillerie/sources.py`
(`python -m quincaillerie.sources`).

<!-- sources: begin -->
| Value | | Unit | Range the source gives | Source |
|---|---|---|---|---|
| `METRIC.M3.d` | 3 | mm |  | [iso4017](#iso4017) |
| `METRIC.M3.P` | 0.5 | mm |  | [iso4017](#iso4017) |
| `METRIC.M3.s` | 5.5 | mm | 5.32 to 5.5 | [iso4017](#iso4017) |
| `METRIC.M3.k` | 2 | mm | 1.875 to 2.125 | [iso4017](#iso4017) |
| `METRIC.M3.m` | 2.4 | mm | 2.15 to 2.4 | [iso4032](#iso4032) |
| `METRIC.M3.washer.d1` | 3.2 | mm |  | [iso7089](#iso7089) |
| `METRIC.M3.washer.d2` | 7 | mm |  | [iso7089](#iso7089) |
| `METRIC.M3.washer.h` | 0.5 | mm | 0.45 to 0.55 | [iso7089](#iso7089) |
| `TOLERANCES.M3.s_min` | 5.32 | mm |  | [iso4017](#iso4017) |
| `TOLERANCES.M3.k_min` | 1.875 | mm |  | [iso4017](#iso4017) |
| `TOLERANCES.M3.k_max` | 2.125 | mm |  | [iso4017](#iso4017) |
| `TOLERANCES.M3.m_min` | 2.15 | mm |  | [iso4032](#iso4032) |
| `TOLERANCES.M3.washer_h.min` | 0.45 | mm |  | [iso7089](#iso7089) |
| `TOLERANCES.M3.washer_h.max` | 0.55 | mm |  | [iso7089](#iso7089) |
| `METRIC.M4.d` | 4 | mm |  | [iso4017](#iso4017) |
| `METRIC.M4.P` | 0.7 | mm |  | [iso4017](#iso4017) |
| `METRIC.M4.s` | 7 | mm | 6.78 to 7 | [iso4017](#iso4017) |
| `METRIC.M4.k` | 2.8 | mm | 2.675 to 2.925 | [iso4017](#iso4017) |
| `METRIC.M4.m` | 3.2 | mm | 2.9 to 3.2 | [iso4032](#iso4032) |
| `METRIC.M4.washer.d1` | 4.3 | mm |  | [iso7089](#iso7089) |
| `METRIC.M4.washer.d2` | 9 | mm |  | [iso7089](#iso7089) |
| `METRIC.M4.washer.h` | 0.8 | mm | 0.7 to 0.9 | [iso7089](#iso7089) |
| `TOLERANCES.M4.s_min` | 6.78 | mm |  | [iso4017](#iso4017) |
| `TOLERANCES.M4.k_min` | 2.675 | mm |  | [iso4017](#iso4017) |
| `TOLERANCES.M4.k_max` | 2.925 | mm |  | [iso4017](#iso4017) |
| `TOLERANCES.M4.m_min` | 2.9 | mm |  | [iso4032](#iso4032) |
| `TOLERANCES.M4.washer_h.min` | 0.7 | mm |  | [iso7089](#iso7089) |
| `TOLERANCES.M4.washer_h.max` | 0.9 | mm |  | [iso7089](#iso7089) |
| `METRIC.M5.d` | 5 | mm |  | [iso4017](#iso4017) |
| `METRIC.M5.P` | 0.8 | mm |  | [iso4017](#iso4017) |
| `METRIC.M5.s` | 8 | mm | 7.78 to 8 | [iso4017](#iso4017) |
| `METRIC.M5.k` | 3.5 | mm | 3.35 to 3.65 | [iso4017](#iso4017) |
| `METRIC.M5.m` | 4.7 | mm | 4.4 to 4.7 | [iso4032](#iso4032) |
| `METRIC.M5.washer.d1` | 5.3 | mm |  | [iso7089](#iso7089) |
| `METRIC.M5.washer.d2` | 10 | mm |  | [iso7089](#iso7089) |
| `METRIC.M5.washer.h` | 1 | mm | 0.9 to 1.1 | [iso7089](#iso7089) |
| `TOLERANCES.M5.s_min` | 7.78 | mm |  | [iso4017](#iso4017) |
| `TOLERANCES.M5.k_min` | 3.35 | mm |  | [iso4017](#iso4017) |
| `TOLERANCES.M5.k_max` | 3.65 | mm |  | [iso4017](#iso4017) |
| `TOLERANCES.M5.m_min` | 4.4 | mm |  | [iso4032](#iso4032) |
| `TOLERANCES.M5.washer_h.min` | 0.9 | mm |  | [iso7089](#iso7089) |
| `TOLERANCES.M5.washer_h.max` | 1.1 | mm |  | [iso7089](#iso7089) |
| `METRIC.M6.d` | 6 | mm |  | [iso4017](#iso4017) |
| `METRIC.M6.P` | 1 | mm |  | [iso4017](#iso4017) |
| `METRIC.M6.s` | 10 | mm | 9.78 to 10 | [iso4017](#iso4017) |
| `METRIC.M6.k` | 4 | mm | 3.85 to 4.15 | [iso4017](#iso4017) |
| `METRIC.M6.m` | 5.2 | mm | 4.9 to 5.2 | [iso4032](#iso4032) |
| `METRIC.M6.washer.d1` | 6.4 | mm |  | [iso7089](#iso7089) |
| `METRIC.M6.washer.d2` | 12 | mm |  | [iso7089](#iso7089) |
| `METRIC.M6.washer.h` | 1.6 | mm | 1.4 to 1.8 | [iso7089](#iso7089) |
| `TOLERANCES.M6.s_min` | 9.78 | mm |  | [iso4017](#iso4017) |
| `TOLERANCES.M6.k_min` | 3.85 | mm |  | [iso4017](#iso4017) |
| `TOLERANCES.M6.k_max` | 4.15 | mm |  | [iso4017](#iso4017) |
| `TOLERANCES.M6.m_min` | 4.9 | mm |  | [iso4032](#iso4032) |
| `TOLERANCES.M6.washer_h.min` | 1.4 | mm |  | [iso7089](#iso7089) |
| `TOLERANCES.M6.washer_h.max` | 1.8 | mm |  | [iso7089](#iso7089) |
| `METRIC.M8.d` | 8 | mm |  | [iso4017](#iso4017) |
| `METRIC.M8.P` | 1.25 | mm |  | [iso4017](#iso4017) |
| `METRIC.M8.s` | 13 | mm | 12.73 to 13 | [iso4017](#iso4017) |
| `METRIC.M8.k` | 5.3 | mm | 5.15 to 5.45 | [iso4017](#iso4017) |
| `METRIC.M8.m` | 6.8 | mm | 6.44 to 6.8 | [iso4032](#iso4032) |
| `METRIC.M8.washer.d1` | 8.4 | mm |  | [iso7089](#iso7089) |
| `METRIC.M8.washer.d2` | 16 | mm |  | [iso7089](#iso7089) |
| `METRIC.M8.washer.h` | 1.6 | mm | 1.4 to 1.8 | [iso7089](#iso7089) |
| `TOLERANCES.M8.s_min` | 12.73 | mm |  | [iso4017](#iso4017) |
| `TOLERANCES.M8.k_min` | 5.15 | mm |  | [iso4017](#iso4017) |
| `TOLERANCES.M8.k_max` | 5.45 | mm |  | [iso4017](#iso4017) |
| `TOLERANCES.M8.m_min` | 6.44 | mm |  | [iso4032](#iso4032) |
| `TOLERANCES.M8.washer_h.min` | 1.4 | mm |  | [iso7089](#iso7089) |
| `TOLERANCES.M8.washer_h.max` | 1.8 | mm |  | [iso7089](#iso7089) |
| `METRIC.M10.d` | 10 | mm |  | [iso4017](#iso4017) |
| `METRIC.M10.P` | 1.5 | mm |  | [iso4017](#iso4017) |
| `METRIC.M10.s` | 16 | mm | 15.73 to 16 | [iso4017](#iso4017) |
| `METRIC.M10.k` | 6.4 | mm | 6.22 to 6.58 | [iso4017](#iso4017) |
| `METRIC.M10.m` | 8.4 | mm | 8.04 to 8.4 | [iso4032](#iso4032) |
| `METRIC.M10.washer.d1` | 10.5 | mm |  | [iso7089](#iso7089) |
| `METRIC.M10.washer.d2` | 20 | mm |  | [iso7089](#iso7089) |
| `METRIC.M10.washer.h` | 2 | mm | 1.8 to 2.2 | [iso7089](#iso7089) |
| `TOLERANCES.M10.s_min` | 15.73 | mm |  | [iso4017](#iso4017) |
| `TOLERANCES.M10.k_min` | 6.22 | mm |  | [iso4017](#iso4017) |
| `TOLERANCES.M10.k_max` | 6.58 | mm |  | [iso4017](#iso4017) |
| `TOLERANCES.M10.m_min` | 8.04 | mm |  | [iso4032](#iso4032) |
| `TOLERANCES.M10.washer_h.min` | 1.8 | mm |  | [iso7089](#iso7089) |
| `TOLERANCES.M10.washer_h.max` | 2.2 | mm |  | [iso7089](#iso7089) |
| `METRIC.M12.d` | 12 | mm |  | [iso4017](#iso4017) |
| `METRIC.M12.P` | 1.75 | mm |  | [iso4017](#iso4017) |
| `METRIC.M12.s` | 18 | mm | 17.73 to 18 | [iso4017](#iso4017) |
| `METRIC.M12.k` | 7.5 | mm | 7.32 to 7.68 | [iso4017](#iso4017) |
| `METRIC.M12.m` | 10.8 | mm | 10.37 to 10.8 | [iso4032](#iso4032) |
| `METRIC.M12.washer.d1` | 13 | mm |  | [iso7089](#iso7089) |
| `METRIC.M12.washer.d2` | 24 | mm |  | [iso7089](#iso7089) |
| `METRIC.M12.washer.h` | 2.5 | mm | 2.3 to 2.7 | [iso7089](#iso7089) |
| `TOLERANCES.M12.s_min` | 17.73 | mm |  | [iso4017](#iso4017) |
| `TOLERANCES.M12.k_min` | 7.32 | mm |  | [iso4017](#iso4017) |
| `TOLERANCES.M12.k_max` | 7.68 | mm |  | [iso4017](#iso4017) |
| `TOLERANCES.M12.m_min` | 10.37 | mm |  | [iso4032](#iso4032) |
| `TOLERANCES.M12.washer_h.min` | 2.3 | mm |  | [iso7089](#iso7089) |
| `TOLERANCES.M12.washer_h.max` | 2.7 | mm |  | [iso7089](#iso7089) |
| `METRIC.M16.d` | 16 | mm |  | [iso4017](#iso4017) |
| `METRIC.M16.P` | 2 | mm |  | [iso4017](#iso4017) |
| `METRIC.M16.s` | 24 | mm | 23.67 to 24 | [iso4017](#iso4017) |
| `METRIC.M16.k` | 10 | mm | 9.82 to 10.18 | [iso4017](#iso4017) |
| `METRIC.M16.m` | 14.8 | mm | 14.1 to 14.8 | [iso4032](#iso4032) |
| `METRIC.M16.washer.d1` | 17 | mm |  | [iso7089](#iso7089) |
| `METRIC.M16.washer.d2` | 30 | mm |  | [iso7089](#iso7089) |
| `METRIC.M16.washer.h` | 3 | mm | 2.7 to 3.3 | [iso7089](#iso7089) |
| `TOLERANCES.M16.s_min` | 23.67 | mm |  | [iso4017](#iso4017) |
| `TOLERANCES.M16.k_min` | 9.82 | mm |  | [iso4017](#iso4017) |
| `TOLERANCES.M16.k_max` | 10.18 | mm |  | [iso4017](#iso4017) |
| `TOLERANCES.M16.m_min` | 14.1 | mm |  | [iso4032](#iso4032) |
| `TOLERANCES.M16.washer_h.min` | 2.7 | mm |  | [iso7089](#iso7089) |
| `TOLERANCES.M16.washer_h.max` | 3.3 | mm |  | [iso7089](#iso7089) |
| `METRIC.M20.d` | 20 | mm |  | [iso4017](#iso4017) |
| `METRIC.M20.P` | 2.5 | mm |  | [iso4017](#iso4017) |
| `METRIC.M20.s` | 30 | mm | 29.67 to 30 | [iso4017](#iso4017) |
| `METRIC.M20.k` | 12.5 | mm | 12.285 to 12.715 | [iso4017](#iso4017) |
| `METRIC.M20.m` | 18 | mm | 16.9 to 18 | [iso4032](#iso4032) |
| `METRIC.M20.washer.d1` | 21 | mm |  | [iso7089](#iso7089) |
| `METRIC.M20.washer.d2` | 37 | mm |  | [iso7089](#iso7089) |
| `METRIC.M20.washer.h` | 3 | mm | 2.7 to 3.3 | [iso7089](#iso7089) |
| `TOLERANCES.M20.s_min` | 29.67 | mm |  | [iso4017](#iso4017) |
| `TOLERANCES.M20.k_min` | 12.285 | mm |  | [iso4017](#iso4017) |
| `TOLERANCES.M20.k_max` | 12.715 | mm |  | [iso4017](#iso4017) |
| `TOLERANCES.M20.m_min` | 16.9 | mm |  | [iso4032](#iso4032) |
| `TOLERANCES.M20.washer_h.min` | 2.7 | mm |  | [iso7089](#iso7089) |
| `TOLERANCES.M20.washer_h.max` | 3.3 | mm |  | [iso7089](#iso7089) |
| `TOLERANCES.M20.nut_s_min` | 29.16 | mm |  | [iso4032](#iso4032) |
| `UNDER_HEAD.M3.dw_min` | 4.57 | mm |  | [jisb1180](#jisb1180) |
| `UNDER_HEAD.M3.c.min` | 0.15 | mm |  | [jisb1180](#jisb1180) |
| `UNDER_HEAD.M3.c.max` | 0.4 | mm |  | [jisb1180](#jisb1180) |
| `UNDER_HEAD.M3.r_min` | 0.1 | mm |  | [jisb1180](#jisb1180) |
| `UNDER_HEAD.M3.da_max` | 3.6 | mm |  | [iso4014_westfield](#iso4014_westfield) |
| `UNDER_HEAD.M4.dw_min` | 5.88 | mm |  | [jisb1180](#jisb1180) |
| `UNDER_HEAD.M4.c.min` | 0.15 | mm |  | [jisb1180](#jisb1180) |
| `UNDER_HEAD.M4.c.max` | 0.4 | mm |  | [jisb1180](#jisb1180) |
| `UNDER_HEAD.M4.r_min` | 0.2 | mm |  | [jisb1180](#jisb1180) |
| `UNDER_HEAD.M4.da_max` | 4.7 | mm |  | [iso4014_westfield](#iso4014_westfield) |
| `UNDER_HEAD.M5.dw_min` | 6.88 | mm |  | [jisb1180](#jisb1180) |
| `UNDER_HEAD.M5.c.min` | 0.15 | mm |  | [jisb1180](#jisb1180) |
| `UNDER_HEAD.M5.c.max` | 0.5 | mm |  | [jisb1180](#jisb1180) |
| `UNDER_HEAD.M5.r_min` | 0.2 | mm |  | [jisb1180](#jisb1180) |
| `UNDER_HEAD.M5.da_max` | 5.7 | mm |  | [iso4014_westfield](#iso4014_westfield) |
| `UNDER_HEAD.M6.dw_min` | 8.88 | mm |  | [jisb1180](#jisb1180) |
| `UNDER_HEAD.M6.c.min` | 0.15 | mm |  | [jisb1180](#jisb1180) |
| `UNDER_HEAD.M6.c.max` | 0.5 | mm |  | [jisb1180](#jisb1180) |
| `UNDER_HEAD.M6.r_min` | 0.25 | mm |  | [jisb1180](#jisb1180) |
| `UNDER_HEAD.M6.da_max` | 6.8 | mm |  | [iso4014_westfield](#iso4014_westfield) |
| `UNDER_HEAD.M8.dw_min` | 11.63 | mm |  | [jisb1180](#jisb1180) |
| `UNDER_HEAD.M8.c.min` | 0.15 | mm |  | [jisb1180](#jisb1180) |
| `UNDER_HEAD.M8.c.max` | 0.6 | mm |  | [jisb1180](#jisb1180) |
| `UNDER_HEAD.M8.r_min` | 0.4 | mm |  | [jisb1180](#jisb1180) |
| `UNDER_HEAD.M8.da_max` | 9.2 | mm |  | [iso4014_westfield](#iso4014_westfield) |
| `UNDER_HEAD.M10.dw_min` | 14.63 | mm |  | [jisb1180](#jisb1180) |
| `UNDER_HEAD.M10.c.min` | 0.15 | mm |  | [jisb1180](#jisb1180) |
| `UNDER_HEAD.M10.c.max` | 0.6 | mm |  | [jisb1180](#jisb1180) |
| `UNDER_HEAD.M10.r_min` | 0.4 | mm |  | [jisb1180](#jisb1180) |
| `UNDER_HEAD.M10.da_max` | 11.2 | mm |  | [iso4014_westfield](#iso4014_westfield) |
| `UNDER_HEAD.M12.dw_min` | 16.63 | mm |  | [jisb1180](#jisb1180) |
| `UNDER_HEAD.M12.c.min` | 0.15 | mm |  | [jisb1180](#jisb1180) |
| `UNDER_HEAD.M12.c.max` | 0.6 | mm |  | [jisb1180](#jisb1180) |
| `UNDER_HEAD.M12.r_min` | 0.6 | mm |  | [jisb1180](#jisb1180) |
| `UNDER_HEAD.M12.da_max` | 13.7 | mm |  | [iso4014_westfield](#iso4014_westfield) |
| `UNDER_HEAD.M16.dw_min` | 22.49 | mm |  | [jisb1180](#jisb1180) |
| `UNDER_HEAD.M16.c.min` | 0.2 | mm |  | [jisb1180](#jisb1180) |
| `UNDER_HEAD.M16.c.max` | 0.8 | mm |  | [jisb1180](#jisb1180) |
| `UNDER_HEAD.M16.r_min` | 0.6 | mm |  | [jisb1180](#jisb1180) |
| `UNDER_HEAD.M16.da_max` | 17.7 | mm |  | [iso4014_westfield](#iso4014_westfield) |
| `UNDER_HEAD.M20.dw_min` | 28.19 | mm |  | [jisb1180](#jisb1180) |
| `UNDER_HEAD.M20.c.min` | 0.2 | mm |  | [jisb1180](#jisb1180) |
| `UNDER_HEAD.M20.c.max` | 0.8 | mm |  | [jisb1180](#jisb1180) |
| `UNDER_HEAD.M20.r_min` | 0.8 | mm |  | [jisb1180](#jisb1180) |
| `UNDER_HEAD.M20.da_max` | 22.4 | mm |  | [iso4014_westfield](#iso4014_westfield) |
| `CAP_SCREW.M3.socket` | 2.5 | mm |  to 2.52 | [jisb1176](#jisb1176) |
| `CAP_SCREW.M3.b` | 18 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M3.dk.min` | 5.32 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M3.dk.max` | 5.5 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M3.k.min` | 2.86 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M3.k.max` | 3 | mm |  to 3 | [jisb1176](#jisb1176) |
| `CAP_SCREW.M3.s.min` | 2.52 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M3.s.max_8.8_10.9` | 2.58 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M3.s.max_12.9` | 2.56 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M3.t_min` | 1.3 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M3.w_min` | 1.15 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M3.v_max` | 0.3 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M3.dw_min` | 5.07 | mm |  to 5.32 | [jisb1176](#jisb1176) |
| `CAP_SCREW.M3.ds_min` | 2.86 | mm |  to 3 | [jisb1176](#jisb1176) |
| `CAP_SCREW.M3.full_to` | 20 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M3.lengths.5` | 5 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M3.lengths.6` | 6 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M3.lengths.8` | 8 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M3.lengths.10` | 10 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M3.lengths.12` | 12 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M3.lengths.16` | 16 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M3.lengths.20` | 20 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M3.lengths.25` | 25 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M3.lengths.30` | 30 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M4.socket` | 3 | mm |  to 3.02 | [jisb1176](#jisb1176) |
| `CAP_SCREW.M4.b` | 20 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M4.dk.min` | 6.78 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M4.dk.max` | 7 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M4.k.min` | 3.82 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M4.k.max` | 4 | mm |  to 4 | [jisb1176](#jisb1176) |
| `CAP_SCREW.M4.s.min` | 3.02 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M4.s.max_8.8_10.9` | 3.08 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M4.s.max_12.9` | 3.08 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M4.t_min` | 2 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M4.w_min` | 1.4 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M4.v_max` | 0.4 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M4.dw_min` | 6.53 | mm |  to 6.78 | [jisb1176](#jisb1176) |
| `CAP_SCREW.M4.ds_min` | 3.82 | mm |  to 4 | [jisb1176](#jisb1176) |
| `CAP_SCREW.M4.full_to` | 25 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M4.lengths.6` | 6 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M4.lengths.8` | 8 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M4.lengths.10` | 10 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M4.lengths.12` | 12 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M4.lengths.16` | 16 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M4.lengths.20` | 20 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M4.lengths.25` | 25 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M4.lengths.30` | 30 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M4.lengths.35` | 35 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M4.lengths.40` | 40 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M5.socket` | 4 | mm |  to 4.02 | [jisb1176](#jisb1176) |
| `CAP_SCREW.M5.b` | 22 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M5.dk.min` | 8.28 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M5.dk.max` | 8.5 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M5.k.min` | 4.82 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M5.k.max` | 5 | mm |  to 5 | [jisb1176](#jisb1176) |
| `CAP_SCREW.M5.s.min` | 4.02 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M5.s.max_8.8_10.9` | 4.095 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M5.s.max_12.9` | 4.095 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M5.t_min` | 2.5 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M5.w_min` | 1.9 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M5.v_max` | 0.5 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M5.dw_min` | 8.03 | mm |  to 8.28 | [jisb1176](#jisb1176) |
| `CAP_SCREW.M5.ds_min` | 4.82 | mm |  to 5 | [jisb1176](#jisb1176) |
| `CAP_SCREW.M5.full_to` | 25 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M5.lengths.8` | 8 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M5.lengths.10` | 10 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M5.lengths.12` | 12 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M5.lengths.16` | 16 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M5.lengths.20` | 20 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M5.lengths.25` | 25 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M5.lengths.30` | 30 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M5.lengths.35` | 35 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M5.lengths.40` | 40 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M5.lengths.45` | 45 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M5.lengths.50` | 50 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M6.socket` | 5 | mm |  to 5.02 | [jisb1176](#jisb1176) |
| `CAP_SCREW.M6.b` | 24 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M6.dk.min` | 9.78 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M6.dk.max` | 10 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M6.k.min` | 5.7 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M6.k.max` | 6 | mm |  to 6 | [jisb1176](#jisb1176) |
| `CAP_SCREW.M6.s.min` | 5.02 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M6.s.max_8.8_10.9` | 5.14 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M6.s.max_12.9` | 5.095 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M6.t_min` | 3 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M6.w_min` | 2.3 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M6.v_max` | 0.6 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M6.dw_min` | 9.38 | mm |  to 9.78 | [jisb1176](#jisb1176) |
| `CAP_SCREW.M6.ds_min` | 5.82 | mm |  to 6 | [jisb1176](#jisb1176) |
| `CAP_SCREW.M6.full_to` | 30 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M6.lengths.10` | 10 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M6.lengths.12` | 12 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M6.lengths.16` | 16 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M6.lengths.20` | 20 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M6.lengths.25` | 25 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M6.lengths.30` | 30 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M6.lengths.35` | 35 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M6.lengths.40` | 40 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M6.lengths.45` | 45 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M6.lengths.50` | 50 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M6.lengths.55` | 55 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M6.lengths.60` | 60 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M8.socket` | 6 | mm |  to 6.02 | [jisb1176](#jisb1176) |
| `CAP_SCREW.M8.b` | 28 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M8.dk.min` | 12.73 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M8.dk.max` | 13 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M8.k.min` | 7.64 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M8.k.max` | 8 | mm |  to 8 | [jisb1176](#jisb1176) |
| `CAP_SCREW.M8.s.min` | 6.02 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M8.s.max_8.8_10.9` | 6.14 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M8.s.max_12.9` | 6.095 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M8.t_min` | 4 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M8.w_min` | 3.3 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M8.v_max` | 0.8 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M8.dw_min` | 12.33 | mm |  to 12.73 | [jisb1176](#jisb1176) |
| `CAP_SCREW.M8.ds_min` | 7.78 | mm |  to 8 | [jisb1176](#jisb1176) |
| `CAP_SCREW.M8.full_to` | 35 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M8.lengths.12` | 12 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M8.lengths.16` | 16 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M8.lengths.20` | 20 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M8.lengths.25` | 25 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M8.lengths.30` | 30 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M8.lengths.35` | 35 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M8.lengths.40` | 40 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M8.lengths.45` | 45 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M8.lengths.50` | 50 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M8.lengths.55` | 55 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M8.lengths.60` | 60 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M8.lengths.65` | 65 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M8.lengths.70` | 70 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M8.lengths.80` | 80 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M10.socket` | 8 | mm |  to 8.025 | [jisb1176](#jisb1176) |
| `CAP_SCREW.M10.b` | 32 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M10.dk.min` | 15.73 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M10.dk.max` | 16 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M10.k.min` | 9.64 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M10.k.max` | 10 | mm |  to 10 | [jisb1176](#jisb1176) |
| `CAP_SCREW.M10.s.min` | 8.025 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M10.s.max_8.8_10.9` | 8.175 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M10.s.max_12.9` | 8.115 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M10.t_min` | 5 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M10.w_min` | 4 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M10.v_max` | 1 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M10.dw_min` | 15.33 | mm |  to 15.73 | [jisb1176](#jisb1176) |
| `CAP_SCREW.M10.ds_min` | 9.78 | mm |  to 10 | [jisb1176](#jisb1176) |
| `CAP_SCREW.M10.full_to` | 40 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M10.lengths.16` | 16 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M10.lengths.20` | 20 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M10.lengths.25` | 25 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M10.lengths.30` | 30 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M10.lengths.35` | 35 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M10.lengths.40` | 40 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M10.lengths.45` | 45 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M10.lengths.50` | 50 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M10.lengths.55` | 55 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M10.lengths.60` | 60 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M10.lengths.65` | 65 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M10.lengths.70` | 70 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M10.lengths.80` | 80 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M10.lengths.90` | 90 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M10.lengths.100` | 100 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M12.socket` | 10 | mm |  to 10.025 | [jisb1176](#jisb1176) |
| `CAP_SCREW.M12.b` | 36 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M12.dk.min` | 17.73 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M12.dk.max` | 18 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M12.k.min` | 11.57 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M12.k.max` | 12 | mm |  to 12 | [jisb1176](#jisb1176) |
| `CAP_SCREW.M12.s.min` | 10.025 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M12.s.max_8.8_10.9` | 10.175 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M12.s.max_12.9` | 10.115 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M12.t_min` | 6 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M12.w_min` | 4.8 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M12.v_max` | 1.2 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M12.dw_min` | 17.23 | mm |  to 17.73 | [jisb1176](#jisb1176) |
| `CAP_SCREW.M12.ds_min` | 11.73 | mm |  to 12 | [jisb1176](#jisb1176) |
| `CAP_SCREW.M12.full_to` | 50 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M12.lengths.20` | 20 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M12.lengths.25` | 25 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M12.lengths.30` | 30 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M12.lengths.35` | 35 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M12.lengths.40` | 40 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M12.lengths.45` | 45 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M12.lengths.50` | 50 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M12.lengths.55` | 55 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M12.lengths.60` | 60 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M12.lengths.65` | 65 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M12.lengths.70` | 70 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M12.lengths.80` | 80 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M12.lengths.90` | 90 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M12.lengths.100` | 100 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M12.lengths.110` | 110 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M12.lengths.120` | 120 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M16.socket` | 14 | mm |  to 14.032 | [jisb1176](#jisb1176) |
| `CAP_SCREW.M16.b` | 44 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M16.dk.min` | 23.67 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M16.dk.max` | 24 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M16.k.min` | 15.57 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M16.k.max` | 16 | mm |  to 16 | [jisb1176](#jisb1176) |
| `CAP_SCREW.M16.s.min` | 14.032 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M16.s.max_8.8_10.9` | 14.212 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M16.s.max_12.9` | 14.142 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M16.t_min` | 8 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M16.w_min` | 6.8 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M16.v_max` | 1.6 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M16.dw_min` | 23.17 | mm |  to 23.67 | [jisb1176](#jisb1176) |
| `CAP_SCREW.M16.ds_min` | 15.73 | mm |  to 16 | [jisb1176](#jisb1176) |
| `CAP_SCREW.M16.full_to` | 60 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M16.lengths.25` | 25 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M16.lengths.30` | 30 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M16.lengths.35` | 35 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M16.lengths.40` | 40 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M16.lengths.45` | 45 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M16.lengths.50` | 50 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M16.lengths.55` | 55 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M16.lengths.60` | 60 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M16.lengths.65` | 65 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M16.lengths.70` | 70 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M16.lengths.80` | 80 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M16.lengths.90` | 90 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M16.lengths.100` | 100 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M16.lengths.110` | 110 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M16.lengths.120` | 120 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M16.lengths.130` | 130 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M16.lengths.140` | 140 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M16.lengths.150` | 150 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M20.socket` | 17 | mm |  to 17.05 | [jisb1176](#jisb1176) |
| `CAP_SCREW.M20.b` | 52 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M20.dk.min` | 29.67 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M20.dk.max` | 30 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M20.k.min` | 19.48 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M20.k.max` | 20 | mm |  to 20 | [jisb1176](#jisb1176) |
| `CAP_SCREW.M20.s.min` | 17.05 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M20.s.max_8.8_10.9` | 17.23 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M20.s.max_12.9` | 17.23 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M20.t_min` | 10 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M20.w_min` | 8.6 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M20.v_max` | 2 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M20.dw_min` | 28.87 | mm |  to 29.67 | [jisb1176](#jisb1176) |
| `CAP_SCREW.M20.ds_min` | 19.67 | mm |  to 20 | [jisb1176](#jisb1176) |
| `CAP_SCREW.M20.full_to` | 70 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M20.lengths.30` | 30 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M20.lengths.35` | 35 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M20.lengths.40` | 40 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M20.lengths.45` | 45 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M20.lengths.50` | 50 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M20.lengths.55` | 55 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M20.lengths.60` | 60 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M20.lengths.65` | 65 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M20.lengths.70` | 70 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M20.lengths.80` | 80 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M20.lengths.90` | 90 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M20.lengths.100` | 100 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M20.lengths.110` | 110 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M20.lengths.120` | 120 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M20.lengths.130` | 130 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M20.lengths.140` | 140 | mm |  | [jisb1176](#jisb1176) |
| `CAP_SCREW.M20.lengths.150` | 150 | mm |  | [jisb1176](#jisb1176) |
| `BOLT.M3.b` | 12 | mm |  | [jisb1180](#jisb1180) |
| `BOLT.M3.ds_min` | 2.86 | mm |  to 3 | [jisb1180](#jisb1180) |
| `BOLT.M3.lengths.20` | 20 | mm |  | [jisb1180](#jisb1180) |
| `BOLT.M3.lengths.25` | 25 | mm |  | [jisb1180](#jisb1180) |
| `BOLT.M3.lengths.30` | 30 | mm |  | [jisb1180](#jisb1180) |
| `BOLT.M4.b` | 14 | mm |  | [jisb1180](#jisb1180) |
| `BOLT.M4.ds_min` | 3.82 | mm |  to 4 | [jisb1180](#jisb1180) |
| `BOLT.M4.lengths.25` | 25 | mm |  | [jisb1180](#jisb1180) |
| `BOLT.M4.lengths.30` | 30 | mm |  | [jisb1180](#jisb1180) |
| `BOLT.M4.lengths.35` | 35 | mm |  | [jisb1180](#jisb1180) |
| `BOLT.M4.lengths.40` | 40 | mm |  | [jisb1180](#jisb1180) |
| `BOLT.M5.b` | 16 | mm |  | [jisb1180](#jisb1180) |
| `BOLT.M5.ds_min` | 4.82 | mm |  to 5 | [jisb1180](#jisb1180) |
| `BOLT.M5.lengths.25` | 25 | mm |  | [jisb1180](#jisb1180) |
| `BOLT.M5.lengths.30` | 30 | mm |  | [jisb1180](#jisb1180) |
| `BOLT.M5.lengths.35` | 35 | mm |  | [jisb1180](#jisb1180) |
| `BOLT.M5.lengths.40` | 40 | mm |  | [jisb1180](#jisb1180) |
| `BOLT.M5.lengths.45` | 45 | mm |  | [jisb1180](#jisb1180) |
| `BOLT.M5.lengths.50` | 50 | mm |  | [jisb1180](#jisb1180) |
| `BOLT.M6.b` | 18 | mm |  | [jisb1180](#jisb1180) |
| `BOLT.M6.ds_min` | 5.82 | mm |  to 6 | [jisb1180](#jisb1180) |
| `BOLT.M6.lengths.30` | 30 | mm |  | [jisb1180](#jisb1180) |
| `BOLT.M6.lengths.35` | 35 | mm |  | [jisb1180](#jisb1180) |
| `BOLT.M6.lengths.40` | 40 | mm |  | [jisb1180](#jisb1180) |
| `BOLT.M6.lengths.45` | 45 | mm |  | [jisb1180](#jisb1180) |
| `BOLT.M6.lengths.50` | 50 | mm |  | [jisb1180](#jisb1180) |
| `BOLT.M6.lengths.55` | 55 | mm |  | [jisb1180](#jisb1180) |
| `BOLT.M6.lengths.60` | 60 | mm |  | [jisb1180](#jisb1180) |
| `BOLT.M8.b` | 22 | mm |  | [jisb1180](#jisb1180) |
| `BOLT.M8.ds_min` | 7.78 | mm |  to 8 | [jisb1180](#jisb1180) |
| `BOLT.M8.lengths.40` | 40 | mm |  | [jisb1180](#jisb1180) |
| `BOLT.M8.lengths.45` | 45 | mm |  | [jisb1180](#jisb1180) |
| `BOLT.M8.lengths.50` | 50 | mm |  | [jisb1180](#jisb1180) |
| `BOLT.M8.lengths.55` | 55 | mm |  | [jisb1180](#jisb1180) |
| `BOLT.M8.lengths.60` | 60 | mm |  | [jisb1180](#jisb1180) |
| `BOLT.M8.lengths.65` | 65 | mm |  | [jisb1180](#jisb1180) |
| `BOLT.M8.lengths.70` | 70 | mm |  | [jisb1180](#jisb1180) |
| `BOLT.M8.lengths.80` | 80 | mm |  | [jisb1180](#jisb1180) |
| `BOLT.M10.b` | 26 | mm |  | [jisb1180](#jisb1180) |
| `BOLT.M10.ds_min` | 9.78 | mm |  to 10 | [jisb1180](#jisb1180) |
| `BOLT.M10.lengths.45` | 45 | mm |  | [jisb1180](#jisb1180) |
| `BOLT.M10.lengths.50` | 50 | mm |  | [jisb1180](#jisb1180) |
| `BOLT.M10.lengths.55` | 55 | mm |  | [jisb1180](#jisb1180) |
| `BOLT.M10.lengths.60` | 60 | mm |  | [jisb1180](#jisb1180) |
| `BOLT.M10.lengths.65` | 65 | mm |  | [jisb1180](#jisb1180) |
| `BOLT.M10.lengths.70` | 70 | mm |  | [jisb1180](#jisb1180) |
| `BOLT.M10.lengths.80` | 80 | mm |  | [jisb1180](#jisb1180) |
| `BOLT.M10.lengths.90` | 90 | mm |  | [jisb1180](#jisb1180) |
| `BOLT.M10.lengths.100` | 100 | mm |  | [jisb1180](#jisb1180) |
| `BOLT.M12.b` | 30 | mm |  | [jisb1180](#jisb1180) |
| `BOLT.M12.ds_min` | 11.73 | mm |  to 12 | [jisb1180](#jisb1180) |
| `BOLT.M12.lengths.50` | 50 | mm |  | [jisb1180](#jisb1180) |
| `BOLT.M12.lengths.55` | 55 | mm |  | [jisb1180](#jisb1180) |
| `BOLT.M12.lengths.60` | 60 | mm |  | [jisb1180](#jisb1180) |
| `BOLT.M12.lengths.65` | 65 | mm |  | [jisb1180](#jisb1180) |
| `BOLT.M12.lengths.70` | 70 | mm |  | [jisb1180](#jisb1180) |
| `BOLT.M12.lengths.80` | 80 | mm |  | [jisb1180](#jisb1180) |
| `BOLT.M12.lengths.90` | 90 | mm |  | [jisb1180](#jisb1180) |
| `BOLT.M12.lengths.100` | 100 | mm |  | [jisb1180](#jisb1180) |
| `BOLT.M12.lengths.110` | 110 | mm |  | [jisb1180](#jisb1180) |
| `BOLT.M12.lengths.120` | 120 | mm |  | [jisb1180](#jisb1180) |
| `BOLT.M16.b` | 38 | mm |  | [jisb1180](#jisb1180) |
| `BOLT.M16.ds_min` | 15.73 | mm |  to 16 | [jisb1180](#jisb1180) |
| `BOLT.M16.lengths.65` | 65 | mm |  | [jisb1180](#jisb1180) |
| `BOLT.M16.lengths.70` | 70 | mm |  | [jisb1180](#jisb1180) |
| `BOLT.M16.lengths.80` | 80 | mm |  | [jisb1180](#jisb1180) |
| `BOLT.M16.lengths.90` | 90 | mm |  | [jisb1180](#jisb1180) |
| `BOLT.M16.lengths.100` | 100 | mm |  | [jisb1180](#jisb1180) |
| `BOLT.M16.lengths.110` | 110 | mm |  | [jisb1180](#jisb1180) |
| `BOLT.M16.lengths.120` | 120 | mm |  | [jisb1180](#jisb1180) |
| `BOLT.M20.b` | 46 | mm |  | [jisb1180](#jisb1180) |
| `BOLT.M20.ds_min` | 19.67 | mm |  to 20 | [jisb1180](#jisb1180) |
| `BOLT.M20.lengths.80` | 80 | mm |  | [jisb1180](#jisb1180) |
| `BOLT.M20.lengths.90` | 90 | mm |  | [jisb1180](#jisb1180) |
| `BOLT.M20.lengths.100` | 100 | mm |  | [jisb1180](#jisb1180) |
| `BOLT.M20.lengths.110` | 110 | mm |  | [jisb1180](#jisb1180) |
| `BOLT.M20.lengths.120` | 120 | mm |  | [jisb1180](#jisb1180) |
| `LENGTHS.6` | 6 | mm |  | [iso4017](#iso4017) |
| `LENGTHS.8` | 8 | mm |  | [iso4017](#iso4017) |
| `LENGTHS.10` | 10 | mm |  | [iso4017](#iso4017) |
| `LENGTHS.12` | 12 | mm |  | [iso4017](#iso4017) |
| `LENGTHS.16` | 16 | mm |  | [iso4017](#iso4017) |
| `LENGTHS.20` | 20 | mm |  | [iso4017](#iso4017) |
| `LENGTHS.25` | 25 | mm |  | [iso4017](#iso4017) |
| `LENGTHS.30` | 30 | mm |  | [iso4017](#iso4017) |
| `LENGTHS.35` | 35 | mm |  | [iso4017](#iso4017) |
| `LENGTHS.40` | 40 | mm |  | [iso4017](#iso4017) |
| `LENGTHS.45` | 45 | mm |  | [iso4017](#iso4017) |
| `LENGTHS.50` | 50 | mm |  | [iso4017](#iso4017) |
| `LENGTHS.55` | 55 | mm |  | [iso4017](#iso4017) |
| `LENGTHS.60` | 60 | mm |  | [iso4017](#iso4017) |
| `LENGTH_TOLERANCE.3` | 0.2 | mm |  | [iso4017](#iso4017) |
| `LENGTH_TOLERANCE.6` | 0.24 | mm |  | [iso4017](#iso4017) |
| `LENGTH_TOLERANCE.10` | 0.29 | mm |  | [iso4017](#iso4017) |
| `LENGTH_TOLERANCE.16` | 0.35 | mm |  | [iso4017](#iso4017) |
| `LENGTH_TOLERANCE.30` | 0.42 | mm |  | [iso4017](#iso4017) |
| `LENGTH_TOLERANCE.50` | 0.5 | mm |  | [iso4017](#iso4017) |
| `LENGTH_TOLERANCE.80` | 0.6 | mm |  | [iso4017](#iso4017) |
| `LENGTH_TOLERANCE.120` | 0.7 | mm |  | [iso4017](#iso4017) |
| `LENGTH_TOLERANCE.150` | 0.8 | mm |  | [iso4017](#iso4017) |
| `CELLS.AAA.d` | 10.5 | mm | 9.5 to 10.5 | [e92](#e92) |
| `CELL_MIN.AAA.d_min` | 9.5 | mm |  | [e92](#e92) |
| `CELLS.AAA.L` | 44.5 | mm | 43.3 to 44.5 | [e92](#e92) |
| `CELL_MIN.AAA.L_min` | 43.3 | mm |  | [e92](#e92) |
| `CELLS.AAA.volts` | 1.5 | V |  | [e92](#e92) |
| `CELLS.AAA.mass` | 11.5 | g |  | [e92](#e92) |
| `CELLS.AAA.nub_d` | 3.8 | mm | 0 to 3.8 | [e92](#e92) |
| `CELLS.AAA.nub_h` | 0.8 | mm | 0.8 to  | [e92](#e92) |
| `CELLS.AAA.F` | 2.5 | N |  | [holder_design](#holder_design) |
| `CELLS.AAA.pre` | 4 | mm |  | [holder_design](#holder_design) |
| `CELLS.AA.d` | 14.5 | mm | 13.5 to 14.5 | [e91](#e91) |
| `CELL_MIN.AA.d_min` | 13.5 | mm |  | [e91](#e91) |
| `CELLS.AA.L` | 50.5 | mm | 49.5 to 50.5 | [e91](#e91) |
| `CELL_MIN.AA.L_min` | 49.5 | mm |  | [e91](#e91) |
| `CELLS.AA.volts` | 1.5 | V |  | [e91](#e91) |
| `CELLS.AA.mass` | 23 | g |  | [e91](#e91) |
| `CELLS.AA.nub_d` | 5.5 | mm | 0 to 5.5 | [e91](#e91) |
| `CELLS.AA.nub_h` | 1 | mm | 1 to  | [e91](#e91) |
| `CELLS.AA.F` | 3.5 | N |  | [holder_design](#holder_design) |
| `CELLS.AA.pre` | 5 | mm |  | [holder_design](#holder_design) |
| `CELLS.C.d` | 26.2 | mm | 24.9 to 26.2 | [e93](#e93) |
| `CELL_MIN.C.d_min` | 24.9 | mm |  | [e93](#e93) |
| `CELLS.C.L` | 50 | mm | 48.5 to 50 | [e93](#e93) |
| `CELL_MIN.C.L_min` | 48.5 | mm |  | [e93](#e93) |
| `CELLS.C.volts` | 1.5 | V |  | [e93](#e93) |
| `CELLS.C.mass` | 66.2 | g |  | [e93](#e93) |
| `CELLS.C.nub_d` | 7.5 | mm | 0 to 7.5 | [e93](#e93) |
| `CELLS.C.nub_h` | 1.5 | mm | 1.5 to  | [e93](#e93) |
| `CELLS.C.F` | 5 | N |  | [holder_design](#holder_design) |
| `CELLS.C.pre` | 5 | mm |  | [holder_design](#holder_design) |
| `CELLS.D.d` | 34.2 | mm | 32.3 to 34.2 | [e95](#e95) |
| `CELL_MIN.D.d_min` | 32.3 | mm |  | [e95](#e95) |
| `CELLS.D.L` | 61.5 | mm | 59.5 to 61.5 | [e95](#e95) |
| `CELL_MIN.D.L_min` | 59.5 | mm |  | [e95](#e95) |
| `CELLS.D.volts` | 1.5 | V |  | [e95](#e95) |
| `CELLS.D.mass` | 139 | g |  | [e95](#e95) |
| `CELLS.D.nub_d` | 9.5 | mm | 0 to 9.5 | [e95](#e95) |
| `CELLS.D.nub_h` | 1.5 | mm | 1.5 to  | [e95](#e95) |
| `CELLS.D.F` | 6 | N |  | [holder_design](#holder_design) |
| `CELLS.D.pre` | 6 | mm |  | [holder_design](#holder_design) |
| `CELLS.CR123A.d` | 17 | mm | 16 to 17 | [el123](#el123) |
| `CELL_MIN.CR123A.d_min` | 16 | mm |  | [el123](#el123) |
| `CELLS.CR123A.L` | 34.5 | mm | 33.5 to 34.5 | [el123](#el123) |
| `CELL_MIN.CR123A.L_min` | 33.5 | mm |  | [el123](#el123) |
| `CELLS.CR123A.volts` | 3 | V |  | [el123](#el123) |
| `CELLS.CR123A.mass` | 16.5 | g |  | [el123](#el123) |
| `CELLS.CR123A.nub_d` | 5 | mm | 0 to  | [cell_nub](#cell_nub) |
| `CELLS.CR123A.nub_h` | 1 | mm | 1 to  | [el123](#el123) |
| `CELLS.CR123A.F` | 3 | N |  | [holder_design](#holder_design) |
| `CELLS.CR123A.pre` | 4 | mm |  | [holder_design](#holder_design) |
| `CELLS.18650.d` | 18.4 | mm | 18.26 to 18.4 | [inr18650](#inr18650) |
| `CELL_MIN.18650.d_min` | 18.26 | mm |  | [inr18650](#inr18650) |
| `CELLS.18650.L` | 65 | mm | 64.7 to 65 | [inr18650](#inr18650) |
| `CELL_MIN.18650.L_min` | 64.7 | mm |  | [inr18650](#inr18650) |
| `CELLS.18650.volts` | 3.6 | V |  | [inr18650](#inr18650) |
| `CELLS.18650.mass` | 43.8 | g | 0 to 45 | [inr18650](#inr18650) |
| `CELLS.18650.nub_d` | 8 | mm | 0 to  | [cell_nub](#cell_nub) |
| `CELLS.18650.nub_h` | 0.5 | mm |  | [cell_nub](#cell_nub) |
| `CELLS.18650.F` | 5 | N |  | [holder_design](#holder_design) |
| `CELLS.18650.pre` | 5 | mm |  | [holder_design](#holder_design) |
| `CELLS.21700.d` | 21.22 | mm | 21 to 21.22 | [inr21700](#inr21700) |
| `CELL_MIN.21700.d_min` | 21 | mm |  | [inr21700_estimate](#inr21700_estimate) |
| `CELLS.21700.L` | 70.3 | mm | 69.95 to 70.3 | [inr21700](#inr21700) |
| `CELL_MIN.21700.L_min` | 69.95 | mm |  | [inr21700_estimate](#inr21700_estimate) |
| `CELLS.21700.volts` | 3.6 | V |  | [inr21700](#inr21700) |
| `CELLS.21700.mass` | 66.8 | g | 0 to 70 | [inr21700_estimate](#inr21700_estimate) |
| `CELLS.21700.nub_d` | 8.5 | mm | 0 to  | [cell_nub](#cell_nub) |
| `CELLS.21700.nub_h` | 0.5 | mm |  | [cell_nub](#cell_nub) |
| `CELLS.21700.F` | 6 | N |  | [holder_design](#holder_design) |
| `CELLS.21700.pre` | 5 | mm |  | [holder_design](#holder_design) |
| `CELLS.9V.L` | 48.5 | mm | 46.4 to 48.5 | [e522](#e522) |
| `CELL_MIN.9V.L_min` | 46.4 | mm |  | [e522](#e522) |
| `CELLS.9V.W` | 26.5 | mm | 24.5 to 26.5 | [e522](#e522) |
| `CELL_MIN.9V.W_min` | 24.5 | mm |  | [e522](#e522) |
| `CELLS.9V.T` | 17.5 | mm | 15.5 to 17.5 | [e522](#e522) |
| `CELL_MIN.9V.T_min` | 15.5 | mm |  | [e522](#e522) |
| `CELLS.9V.volts` | 9 | V |  | [e522](#e522) |
| `CELLS.9V.mass` | 45.6 | g |  | [e522](#e522) |
| `CELLS.9V.F` | 4 | N |  | [holder_design](#holder_design) |
| `CELLS.9V.pre` | 5 | mm |  | [holder_design](#holder_design) |
| `CELLS.CR2032.d` | 20 | mm | 19.7 to 20 | [cr2032](#cr2032) |
| `CELL_MIN.CR2032.d_min` | 19.7 | mm |  | [cr2032](#cr2032) |
| `CELLS.CR2032.h` | 3.2 | mm | 2.9 to 3.2 | [cr2032](#cr2032) |
| `CELL_MIN.CR2032.h_min` | 2.9 | mm |  | [cr2032](#cr2032) |
| `CELLS.CR2032.volts` | 3 | V |  | [cr2032](#cr2032) |
| `CELLS.CR2032.mass` | 3 | g |  | [cr2032](#cr2032) |
| `CELLS.CR2032.F` | 3 | N |  | [holder_design](#holder_design) |
| `CELLS.LR44.d` | 11.6 | mm | 11.3 to 11.6 | [lr44](#lr44) |
| `CELL_MIN.LR44.d_min` | 11.3 | mm |  | [lr44](#lr44) |
| `CELLS.LR44.h` | 5.4 | mm | 5 to 5.4 | [lr44](#lr44) |
| `CELL_MIN.LR44.h_min` | 5 | mm |  | [lr44](#lr44) |
| `CELLS.LR44.volts` | 1.5 | V |  | [lr44](#lr44) |
| `CELLS.LR44.mass` | 1.9 | g |  | [lr44](#lr44) |
| `CELLS.LR44.F` | 2 | N |  | [holder_design](#holder_design) |
| `variation.STEEL_DENSITY` | 7850 | kg/m³ |  | [steel](#steel) |
| `variation.DENSITY.stainless_a2` | 7930 | kg/m³ | 7480 to 8000 | [alloys](#alloys) |
| `variation.DENSITY.brass` | 8500 | kg/m³ |  | [alloys](#alloys) |
| `batteries.G_STEEL` | 79 | GPa |  | [music_wire](#music_wire) |
| `batteries.ABS_DENSITY` | 1050 | kg/m³ | 1040 to 1060 | [abs](#abs) |
| `batteries.FRICTION` | 0.3 |  |  | [plastic_friction](#plastic_friction) |
| `variation.FRICTION.zinc_clear` | 0.19 |  | 0.14 to 0.24 | [friction_classes](#friction_classes) |
| `variation.FRICTION.zinc_yellow` | 0.19 |  | 0.14 to 0.24 | [friction_classes](#friction_classes) |
| `variation.FRICTION.black_oxide` | 0.12 |  | 0.08 to 0.16 | [friction_classes](#friction_classes) |
| `variation.FRICTION.stainless_a2` | 0.375 |  | 0.3 to 0.45 | [friction_class_estimate](#friction_class_estimate) |
| `variation.FRICTION.steel_plain` | 0.19 |  | 0.14 to 0.24 | [friction_classes](#friction_classes) |
| `variation.FRICTION.brass` | 0.19 |  | 0.14 to 0.24 | [friction_class_estimate](#friction_class_estimate) |
| `fits: es of a g thread, constant` | 15 | µm |  | [iso965](#iso965) |
| `fits: es of a g thread, per mm of pitch` | 11 | µm |  | [iso965](#iso965) |
| `fits: Td2 grade 6, factor` | 90 | µm |  | [iso965](#iso965) |
| `fits: TD2 grade 6 / Td2 grade 6` | 1.32 |  |  | [iso965](#iso965) |
| `fits.GRADE_5_RATIO` | 0.8 |  |  | [iso965_grade5](#iso965_grade5) |
| `fits.DIAMETER_STEPS.0.99-1.4` | 1.4 | mm |  | [iso965](#iso965) |
| `fits.DIAMETER_STEPS.1.4-2.8` | 2.8 | mm |  | [iso965](#iso965) |
| `fits.DIAMETER_STEPS.2.8-5.6` | 5.6 | mm |  | [iso965](#iso965) |
| `fits.DIAMETER_STEPS.5.6-11.2` | 11.2 | mm |  | [iso965](#iso965) |
| `fits.DIAMETER_STEPS.11.2-22.4` | 22.4 | mm |  | [iso965](#iso965) |
| `fits.DIAMETER_STEPS.22.4-45.0` | 45 | mm |  | [iso965](#iso965) |
| `PINS.2.c` | 0.35 | mm |  | [iso8734_ita](#iso8734_ita) |
| `PINS.2.crown` | 0.18 | mm |  | [din6325_crown](#din6325_crown) |
| `PINS.2.lengths.min` | 5 | mm |  | [iso8734_ita](#iso8734_ita) |
| `PINS.2.lengths.max` | 20 | mm |  | [iso8734_ita](#iso8734_ita) |
| `PINS.3.c` | 0.5 | mm |  | [iso8734_ita](#iso8734_ita) |
| `PINS.3.crown` | 0.3 | mm |  | [din6325_crown](#din6325_crown) |
| `PINS.3.lengths.min` | 8 | mm |  | [iso8734_ita](#iso8734_ita) |
| `PINS.3.lengths.max` | 30 | mm |  | [iso8734_ita](#iso8734_ita) |
| `PINS.4.c` | 0.63 | mm |  | [iso8734_ita](#iso8734_ita) |
| `PINS.4.crown` | 0.4 | mm |  | [din6325_crown](#din6325_crown) |
| `PINS.4.lengths.min` | 10 | mm |  | [iso8734_ita](#iso8734_ita) |
| `PINS.4.lengths.max` | 40 | mm |  | [iso8734_ita](#iso8734_ita) |
| `PINS.5.c` | 0.8 | mm |  | [iso8734_ita](#iso8734_ita) |
| `PINS.5.crown` | 0.5 | mm |  | [din6325_crown](#din6325_crown) |
| `PINS.5.lengths.min` | 12 | mm |  | [iso8734_ita](#iso8734_ita) |
| `PINS.5.lengths.max` | 50 | mm |  | [iso8734_ita](#iso8734_ita) |
| `PINS.6.c` | 1.2 | mm |  | [iso8734_ita](#iso8734_ita) |
| `PINS.6.crown` | 0.6 | mm |  | [din6325_crown](#din6325_crown) |
| `PINS.6.lengths.min` | 14 | mm |  | [iso8734_ita](#iso8734_ita) |
| `PINS.6.lengths.max` | 60 | mm |  | [iso8734_ita](#iso8734_ita) |
| `PINS.8.c` | 1.6 | mm |  | [iso8734_ita](#iso8734_ita) |
| `PINS.8.crown` | 0.8 | mm |  | [din6325_crown](#din6325_crown) |
| `PINS.8.lengths.min` | 18 | mm |  | [iso8734_ita](#iso8734_ita) |
| `PINS.8.lengths.max` | 80 | mm |  | [iso8734_ita](#iso8734_ita) |
| `PINS.10.c` | 2 | mm |  | [iso8734_ita](#iso8734_ita) |
| `PINS.10.crown` | 1 | mm |  | [din6325_crown](#din6325_crown) |
| `PINS.10.lengths.min` | 22 | mm |  | [iso8734_ita](#iso8734_ita) |
| `PINS.10.lengths.max` | 100 | mm |  | [iso8734_ita](#iso8734_ita) |
| `PINS.12.c` | 2.5 | mm |  | [iso8734_ita](#iso8734_ita) |
| `PINS.12.crown` | 1.3 | mm |  | [din6325_crown](#din6325_crown) |
| `PINS.12.lengths.min` | 26 | mm |  | [iso8734_ita](#iso8734_ita) |
| `PINS.12.lengths.max` | 100 | mm |  | [iso8734_ita](#iso8734_ita) |
| `PINS.16.c` | 3 | mm |  | [iso8734_ita](#iso8734_ita) |
| `PINS.16.crown` | 1.7 | mm |  | [din6325_crown](#din6325_crown) |
| `PINS.16.lengths.min` | 40 | mm |  | [iso8734_ita](#iso8734_ita) |
| `PINS.16.lengths.max` | 100 | mm |  | [iso8734_ita](#iso8734_ita) |
| `PINS.20.c` | 3.5 | mm |  | [iso8734_ita](#iso8734_ita) |
| `PINS.20.crown` | 2 | mm |  | [din6325_crown](#din6325_crown) |
| `PINS.20.lengths.min` | 50 | mm |  | [iso8734_ita](#iso8734_ita) |
| `PINS.20.lengths.max` | 100 | mm |  | [iso8734_ita](#iso8734_ita) |
| `PIN_CHAMFER_DEG` | 15 | ° |  | [pin_chamfer](#pin_chamfer) |
| `HOLE_CHAMFER_MM.min` | 0.2 | mm |  | [hole_chamfer](#hole_chamfer) |
| `HOLE_CHAMFER_MM.max` | 0.4 | mm |  | [hole_chamfer](#hole_chamfer) |
| `dowels.crown_radius / d` | 1 |  |  | [din6325](#din6325) |
| `PIN_LENGTHS.3` | 3 | mm |  | [iso8734_ita](#iso8734_ita) |
| `PIN_LENGTHS.4` | 4 | mm |  | [iso8734_ita](#iso8734_ita) |
| `PIN_LENGTHS.5` | 5 | mm |  | [iso8734_ita](#iso8734_ita) |
| `PIN_LENGTHS.6` | 6 | mm |  | [iso8734_ita](#iso8734_ita) |
| `PIN_LENGTHS.8` | 8 | mm |  | [iso8734_ita](#iso8734_ita) |
| `PIN_LENGTHS.10` | 10 | mm |  | [iso8734_ita](#iso8734_ita) |
| `PIN_LENGTHS.12` | 12 | mm |  | [iso8734_ita](#iso8734_ita) |
| `PIN_LENGTHS.14` | 14 | mm |  | [iso8734_ita](#iso8734_ita) |
| `PIN_LENGTHS.16` | 16 | mm |  | [iso8734_ita](#iso8734_ita) |
| `PIN_LENGTHS.18` | 18 | mm |  | [iso8734_ita](#iso8734_ita) |
| `PIN_LENGTHS.20` | 20 | mm |  | [iso8734_ita](#iso8734_ita) |
| `PIN_LENGTHS.22` | 22 | mm |  | [iso8734_ita](#iso8734_ita) |
| `PIN_LENGTHS.24` | 24 | mm |  | [iso8734_ita](#iso8734_ita) |
| `PIN_LENGTHS.26` | 26 | mm |  | [iso8734_ita](#iso8734_ita) |
| `PIN_LENGTHS.28` | 28 | mm |  | [iso8734_ita](#iso8734_ita) |
| `PIN_LENGTHS.30` | 30 | mm |  | [iso8734_ita](#iso8734_ita) |
| `PIN_LENGTHS.32` | 32 | mm |  | [iso8734_ita](#iso8734_ita) |
| `PIN_LENGTHS.35` | 35 | mm |  | [iso8734_ita](#iso8734_ita) |
| `PIN_LENGTHS.40` | 40 | mm |  | [iso8734_ita](#iso8734_ita) |
| `PIN_LENGTHS.45` | 45 | mm |  | [iso8734_ita](#iso8734_ita) |
| `PIN_LENGTHS.50` | 50 | mm |  | [iso8734_ita](#iso8734_ita) |
| `PIN_LENGTHS.55` | 55 | mm |  | [iso8734_ita](#iso8734_ita) |
| `PIN_LENGTHS.60` | 60 | mm |  | [iso8734_ita](#iso8734_ita) |
| `PIN_LENGTHS.65` | 65 | mm |  | [iso8734_ita](#iso8734_ita) |
| `PIN_LENGTHS.70` | 70 | mm |  | [iso8734_ita](#iso8734_ita) |
| `PIN_LENGTHS.75` | 75 | mm |  | [iso8734_ita](#iso8734_ita) |
| `PIN_LENGTHS.80` | 80 | mm |  | [iso8734_ita](#iso8734_ita) |
| `PIN_LENGTHS.85` | 85 | mm |  | [iso8734_ita](#iso8734_ita) |
| `PIN_LENGTHS.90` | 90 | mm |  | [iso8734_ita](#iso8734_ita) |
| `PIN_LENGTHS.95` | 95 | mm |  | [iso8734_ita](#iso8734_ita) |
| `PIN_LENGTHS.100` | 100 | mm |  | [iso8734_ita](#iso8734_ita) |
| `PIN_LENGTH_TOLERANCE.10` | 0.25 | mm |  | [iso8734_ee](#iso8734_ee) |
| `PIN_LENGTH_TOLERANCE.50` | 0.5 | mm |  | [iso8734_ee](#iso8734_ee) |
| `PIN_LENGTH_TOLERANCE.100` | 0.75 | mm |  | [iso8734_ee](#iso8734_ee) |
| `PIN_M6.0-3.lower` | 2 | µm |  | [iso286_bossard](#iso286_bossard) |
| `PIN_M6.0-3.upper` | 8 | µm |  | [iso286_bossard](#iso286_bossard) |
| `PIN_M6.3-6.lower` | 4 | µm |  | [iso286_bossard](#iso286_bossard) |
| `PIN_M6.3-6.upper` | 12 | µm |  | [iso286_bossard](#iso286_bossard) |
| `PIN_M6.6-10.lower` | 6 | µm |  | [iso286_bossard](#iso286_bossard) |
| `PIN_M6.6-10.upper` | 15 | µm |  | [iso286_bossard](#iso286_bossard) |
| `PIN_M6.10-18.lower` | 7 | µm |  | [iso286_bossard](#iso286_bossard) |
| `PIN_M6.10-18.upper` | 18 | µm |  | [iso286_bossard](#iso286_bossard) |
| `PIN_M6.18-30.lower` | 8 | µm |  | [iso286_bossard](#iso286_bossard) |
| `PIN_M6.18-30.upper` | 21 | µm |  | [iso286_bossard](#iso286_bossard) |
| `HOLE_LIMITS.H7.0-3.lower` | 0 | µm |  | [iso286_bossard](#iso286_bossard) |
| `HOLE_LIMITS.H7.0-3.upper` | 10 | µm |  | [iso286_bossard](#iso286_bossard) |
| `HOLE_LIMITS.H7.3-6.lower` | 0 | µm |  | [iso286_bossard](#iso286_bossard) |
| `HOLE_LIMITS.H7.3-6.upper` | 12 | µm |  | [iso286_bossard](#iso286_bossard) |
| `HOLE_LIMITS.H7.6-10.lower` | 0 | µm |  | [iso286_bossard](#iso286_bossard) |
| `HOLE_LIMITS.H7.6-10.upper` | 15 | µm |  | [iso286_bossard](#iso286_bossard) |
| `HOLE_LIMITS.H7.10-18.lower` | 0 | µm |  | [iso286_bossard](#iso286_bossard) |
| `HOLE_LIMITS.H7.10-18.upper` | 18 | µm |  | [iso286_bossard](#iso286_bossard) |
| `HOLE_LIMITS.H7.18-30.lower` | 0 | µm |  | [iso286_bossard](#iso286_bossard) |
| `HOLE_LIMITS.H7.18-30.upper` | 21 | µm |  | [iso286_bossard](#iso286_bossard) |
| `HOLE_LIMITS.G7.0-3.lower` | 2 | µm |  | [iso286_b42](#iso286_b42) |
| `HOLE_LIMITS.G7.0-3.upper` | 12 | µm |  | [iso286_b42](#iso286_b42) |
| `HOLE_LIMITS.G7.3-6.lower` | 4 | µm |  | [iso286_b42](#iso286_b42) |
| `HOLE_LIMITS.G7.3-6.upper` | 16 | µm |  | [iso286_b42](#iso286_b42) |
| `HOLE_LIMITS.G7.6-10.lower` | 5 | µm |  | [iso286_b42](#iso286_b42) |
| `HOLE_LIMITS.G7.6-10.upper` | 20 | µm |  | [iso286_b42](#iso286_b42) |
| `HOLE_LIMITS.G7.10-18.lower` | 6 | µm |  | [iso286_b42](#iso286_b42) |
| `HOLE_LIMITS.G7.10-18.upper` | 24 | µm |  | [iso286_b42](#iso286_b42) |
| `HOLE_LIMITS.G7.18-30.lower` | 7 | µm |  | [iso286_b42](#iso286_b42) |
| `HOLE_LIMITS.G7.18-30.upper` | 28 | µm |  | [iso286_b42](#iso286_b42) |
| `HOLE_LIMITS.F8.0-3.lower` | 6 | µm |  | [iso286_bossard](#iso286_bossard) |
| `HOLE_LIMITS.F8.0-3.upper` | 20 | µm |  | [iso286_bossard](#iso286_bossard) |
| `HOLE_LIMITS.F8.3-6.lower` | 10 | µm |  | [iso286_bossard](#iso286_bossard) |
| `HOLE_LIMITS.F8.3-6.upper` | 28 | µm |  | [iso286_bossard](#iso286_bossard) |
| `HOLE_LIMITS.F8.6-10.lower` | 13 | µm |  | [iso286_bossard](#iso286_bossard) |
| `HOLE_LIMITS.F8.6-10.upper` | 35 | µm |  | [iso286_bossard](#iso286_bossard) |
| `HOLE_LIMITS.F8.10-18.lower` | 16 | µm |  | [iso286_bossard](#iso286_bossard) |
| `HOLE_LIMITS.F8.10-18.upper` | 43 | µm |  | [iso286_bossard](#iso286_bossard) |
| `HOLE_LIMITS.F8.18-30.lower` | 20 | µm |  | [iso286_bossard](#iso286_bossard) |
| `HOLE_LIMITS.F8.18-30.upper` | 53 | µm |  | [iso286_bossard](#iso286_bossard) |
| `ROUND_PEGS.4.hole` | 4.1 | mm |  | [factory_pegs](#factory_pegs) |
| `ROUND_PEGS.8.hole` | 8.1 | mm |  | [factory_pegs](#factory_pegs) |
| `ROUND_PEGS.12.hole` | 12.2 | mm |  | [factory_pegs](#factory_pegs) |
| `ROUND_PEGS.16.hole` | 16.5 | mm |  | [factory_pegs](#factory_pegs) |
| `RECT_PEGS.4.b` | 4 | mm |  | [factory_pegs](#factory_pegs) |
| `RECT_PEGS.4.h` | 4 | mm |  | [factory_pegs](#factory_pegs) |
| `RECT_PEGS.4.b_tol` | 0.03 | mm |  | [misumi_ket](#misumi_ket) |
| `RECT_PEGS.4.h_tol` | 0.03 | mm |  | [misumi_ket](#misumi_ket) |
| `RECT_PEGS.4.c.min` | 0.16 | mm |  | [misumi_ket](#misumi_ket) |
| `RECT_PEGS.4.c.max` | 0.25 | mm |  | [misumi_ket](#misumi_ket) |
| `RECT_PEGS.4.hole.width` | 4.11 | mm |  | [factory_pegs](#factory_pegs) |
| `RECT_PEGS.4.hole.thickness` | 4.11 | mm |  | [factory_pegs](#factory_pegs) |
| `RECT_PEGS.8.b` | 8 | mm |  | [factory_pegs](#factory_pegs) |
| `RECT_PEGS.8.h` | 7 | mm |  | [factory_pegs](#factory_pegs) |
| `RECT_PEGS.8.b_tol` | 0.036 | mm |  | [misumi_ket](#misumi_ket) |
| `RECT_PEGS.8.h_tol` | 0.09 | mm |  | [misumi_ket](#misumi_ket) |
| `RECT_PEGS.8.c.min` | 0.25 | mm |  | [misumi_ket](#misumi_ket) |
| `RECT_PEGS.8.c.max` | 0.4 | mm |  | [misumi_ket](#misumi_ket) |
| `RECT_PEGS.8.hole.width` | 8.1444 | mm |  | [factory_pegs](#factory_pegs) |
| `RECT_PEGS.8.hole.thickness` | 7.134 | mm |  | [factory_pegs](#factory_pegs) |
| `RECT_PEGS.12.b` | 12 | mm |  | [factory_pegs](#factory_pegs) |
| `RECT_PEGS.12.h` | 8 | mm |  | [factory_pegs](#factory_pegs) |
| `RECT_PEGS.12.b_tol` | 0.043 | mm |  | [misumi_ket](#misumi_ket) |
| `RECT_PEGS.12.h_tol` | 0.09 | mm |  | [misumi_ket](#misumi_ket) |
| `RECT_PEGS.12.c.min` | 0.4 | mm |  | [misumi_ket](#misumi_ket) |
| `RECT_PEGS.12.c.max` | 0.6 | mm |  | [misumi_ket](#misumi_ket) |
| `RECT_PEGS.12.hole.width` | 12.1778 | mm |  | [factory_pegs](#factory_pegs) |
| `RECT_PEGS.12.hole.thickness` | 8.1374 | mm |  | [factory_pegs](#factory_pegs) |
| `RECT_PEGS.16.b` | 16 | mm |  | [factory_pegs](#factory_pegs) |
| `RECT_PEGS.16.h` | 10 | mm |  | [factory_pegs](#factory_pegs) |
| `RECT_PEGS.16.b_tol` | 0.043 | mm |  | [misumi_ket](#misumi_ket) |
| `RECT_PEGS.16.h_tol` | 0.09 | mm |  | [misumi_ket](#misumi_ket) |
| `RECT_PEGS.16.c.min` | 0.4 | mm |  | [misumi_ket](#misumi_ket) |
| `RECT_PEGS.16.c.max` | 0.6 | mm |  | [misumi_ket](#misumi_ket) |
| `RECT_PEGS.16.hole.width` | 16.2182 | mm |  | [factory_pegs](#factory_pegs) |
| `RECT_PEGS.16.hole.thickness` | 10.1576 | mm |  | [factory_pegs](#factory_pegs) |
| `PEG_G6.3-6.lower` | -12 | µm |  | [iso286_g6](#iso286_g6) |
| `PEG_G6.3-6.upper` | -4 | µm |  | [iso286_g6](#iso286_g6) |
| `PEG_G6.6-10.lower` | -14 | µm |  | [iso286_g6](#iso286_g6) |
| `PEG_G6.6-10.upper` | -5 | µm |  | [iso286_g6](#iso286_g6) |
| `PEG_G6.10-18.lower` | -17 | µm |  | [iso286_g6](#iso286_g6) |
| `PEG_G6.10-18.upper` | -6 | µm |  | [iso286_g6](#iso286_g6) |
| `PEG_LENGTH` | 50 | mm |  | [factory_pegs](#factory_pegs) |
| `ROUND_PEG_LENGTH_TOL` | 0.3 | mm |  | [misumi_rgocg](#misumi_rgocg) |
| `RECT_PEG_LENGTH_TOL.lower` | -0.25 | mm |  | [misumi_key_length](#misumi_key_length) |
| `RECT_PEG_LENGTH_TOL.upper` | 0 | mm |  | [misumi_key_length](#misumi_key_length) |
| `ROUND_PEG_CHAMFER` | 0.5 | mm |  | [misumi_rgocg](#misumi_rgocg) |
| `PEG_HOLE_SIDE` | 40 | mm |  | [industreal_pegs](#industreal_pegs) |
| `PEG_HOLE_HEIGHT` | 28 | mm |  | [industreal_pegs](#industreal_pegs) |
| `PEG_HOLE_DEPTH` | 23 | mm |  | [industreal_pegs](#industreal_pegs) |

### Sources

- <a id="iso4017"></a>**iso4017** (standard table): Westfield Fasteners, ISO 4017 hex head set screw specification: table 1 (pitch, s, k, product grade A) and table 3 (length tolerances). <https://westfieldfasteners.co.uk/Standards/ScrewBolt-HexHd4017-M-THRfull.pdf>
- <a id="jisb1180"></a>**jisb1180** (standard table): Miki Pulley, hexagon bolts, excerpt from JIS B 1180 (part grade A, the ISO 4014 and ISO 4017 heads): b (reference, l up to 125 mm), ds, dw, c, r, and the nominal lengths with ls min and lg max; lg max = l - b, ls min = lg max - 5 P. <https://mikipulley.co.jp/EN/Services/Tech_data/tech09.html>
- <a id="jisb1176"></a>**jisb1176** (standard table): Misumi, hexagon socket head cap screws, excerpts from JIS B 1176 (which corresponds to ISO 4762:2004): b, dk, k, s (8.8 and 10.9; 12.9), t, w, v, dw, ds, and the nominal lengths with ls min and lg max (lg max = l - b, ls min = lg max - 5 P; shorter lengths threaded to the head); lengths per size checked against Engineers Edge's ISO 4762 table. The length tolerance is the product grade A one, as for ISO 4017; for M16 and M20 the lengths stop at 150 mm, the longest that tolerance table covers (the tables go on to 160 and 200 mm). <https://hu.misumi-ec.com/pdf/fa/2014/P2_1891-1892_F80_EN.pdf>, <https://engineersedge.com/iso_socket_head_screw.htm>
- <a id="iso965_grade5"></a>**iso965_grade5** (handbook): Machinery's Handbook, 31st edition, pitch-diameter tolerances of external metric threads, Td2 by grade (ISO 965-1): grade 5 is 0.8 of grade 6 in every row (e.g. 0.200 / 0.250, 0.224 / 0.280 mm); 5g6g is a grade 5 pitch diameter in position g, the class ISO 4762 asks for property class 12.9. <https://online.flippingbook.com/view/954046886/656>, <https://amesweb.info/Fasteners/Screws/Metric-Hexagon-Socket-Head-Cap-Screw-Dimensions.aspx>
- <a id="iso4014_westfield"></a>**iso4014_westfield** (standard table): Westfield Fasteners, ISO 4014 partly threaded hex bolts: table 1 (b, c, da, dw, r). <https://www.westfieldfasteners.co.uk/Standards/ScrewBolt-HexHd4014-M-THRpart.pdf>
- <a id="tip_chamfer"></a>**tip_chamfer** (estimate): the chamfer at the tip of a screw or bolt. Estimate: the standard for the ends of threaded parts (ISO 4753) is not public, and the tables used here give no size for the chamfer; Quincaillerie cuts it from the thread's minor to its major diameter over one pitch
- <a id="fillet_shape"></a>**fillet_shape** (estimate): the shape of the fillet under the head. Estimate: the tables give its radius r (r min, and r max = (da max - d) / 2), not its curve; a straight line from the bearing face to the shank stands for the arc
- <a id="iso4032"></a>**iso4032** (standard table): Böllhoff, ISO 4032 hexagon nuts, steel 10, data sheet (m min and max, s min and max). <https://eshop-ro.boellhoff.com/out/media/pdf/ISO_4032_Stahl_10___en.pdf>
- <a id="iso7089"></a>**iso7089** (standard table): AMES, metric flat washer dimensions chart, after ISO 7089:2000 (d1, d2, h with their limits). <https://amesweb.info/Fasteners/Washers/Standard-Metric-Flat-Washer-Sizes-Dimensions-Chart.aspx>
- <a id="iso965"></a>**iso965** (handbook): Machinery's Handbook, 31st edition, ISO metric threads: fundamental deviations (es g = −(15 + 11 P) µm, EI H = 0) and the grade ratios (TD2 grade 6 = 1.32 Td2(6)); Td2 = 90 P^0.4 d^0.1 µm checked against RoyMech's M20 6g example (170 µm; the formula gives 171). <https://online.flippingbook.com/view/954046886/678/>, <https://online.flippingbook.com/view/954046886/656>, <https://roymech.org/Useful_Tables/Screws/Thread_tol.html>
- <a id="steel"></a>**steel** (handbook): Engineering ToolBox, metals and alloys densities: steel 7850 kg/m³, stainless steel 7480 to 8000. <https://www.engineeringtoolbox.com/metal-alloys-densities-d_50.html>
- <a id="alloys"></a>**alloys** (handbook): Project Materials, metal density chart: stainless steel 304 7930 kg/m³, brass 8.5 g/cm³. <https://blog.projectmaterials.com/steel/density-of-metals>, <https://blog.projectmaterials.com/category/products/steel/density-of-metals/>
- <a id="friction_classes"></a>**friction_classes** (handbook): Bossard technical data F-044, friction coefficient classes of VDI 2230 (2015) for screw joints, thread and bearing face (µG, µK): A 0.04 to 0.10, B 0.08 to 0.16, C 0.14 to 0.24, D 0.20 to 0.35, E 0.30 and above; black tempered, phosphated and galvanic zinc surfaces with oil or as delivered B; bright metal as delivered (lightly oiled) C; galvanic zinc unlubricated C; austenitic steel with oil D, unlubricated E. <https://www.bossard.com.cn/-/media/bossard-group/website/documents/technical-resources/en/f-044-en.pdf>, <https://amesweb.info/Screws/bolt-screw-friction-coefficient-table.aspx>
- <a id="friction_class_estimate"></a>**friction_class_estimate** (estimate): friction class of brass, the top of class E, and how rust and dirt raise friction. Estimate: brass is not in the VDI 2230 table: it takes the classes of bright steel (C as delivered, B oiled); class E has no upper limit, 0.45 is the highest drawn; rust (up to ×1.72) and dirt (up to ×1.24) raise the class value, within 0.6: the table covers clean parts only
- <a id="music_wire"></a>**music_wire** (handbook): Master Spring, properties of spring materials: music wire ASTM A228, modulus in torsion 79.3 GPa. <https://www.masterspring.com/wp-content/uploads/2021/12/properties_of_materials.pdf>
- <a id="abs"></a>**abs** (datasheet): ABS technical data sheet: density 1.04 to 1.06 g/cm³ (ISO 1183). <https://cdn.shopify.com/s/files/1/0811/4978/8498/files/ABS_Technical_Data_Sheet.pdf>
- <a id="plastic_friction"></a>**plastic_friction** (estimate): friction of a cell's label and can on an ABS holder. Estimate: a typical dry plastic-on-metal friction; no measurement or table was consulted
- <a id="holder_design"></a>**holder_design** (estimate): a holder's contact force and its spring's compression when the cell is in. Estimate: the order of magnitude of coil-spring and leaf-clip battery contacts; no holder datasheet was consulted. The holders are Quincaillerie's own design, not a product
- <a id="cell_nub"></a>**cell_nub** (estimate): the size of a cell's + button where its datasheet gives none, or only a bound. Estimate: from photographs of the cells; within the datasheet's bounds where it gives them
- <a id="e92"></a>**e92** (datasheet): Energizer EN92 (AAA, LR03): dimensions with their limits, typical weight 11.5 g. <https://data.energizer.com/pdfs/EN92EU0126.pdf>
- <a id="e91"></a>**e91** (datasheet): Energizer EN91 (AA, LR6): dimensions with their limits; typical weight 23.0 g (E91). <https://www.farnell.com/datasheets/1820701.pdf>, <https://www.farnell.com/datasheets/1571853.pdf>
- <a id="e93"></a>**e93** (datasheet): Energizer EN93 (C, LR14): dimensions with their limits, typical weight 66.2 g. <https://assets.rs-online.com/v1698850124/Datasheets/8c7d1b3f002ec64ffb1a006ef4798df6.pdf>
- <a id="e95"></a>**e95** (datasheet): Energizer EN95 (D, LR20): dimensions with their limits; typical weight 139 g (Max Plus EP95). <https://files.batteryjunction.com/frontend/files/EN95.pdf>, <https://data.energizer.com/pdfs/ep95.pdf>
- <a id="el123"></a>**el123** (datasheet): Energizer 123 (EL123AP, CR17345): dimensions with their limits; typical weight 16.5 g. <https://www.farnell.com/datasheets/1820684.pdf>, <https://cdn.shopify.com/s/files/1/0481/9678/0183/files/123.pdf>
- <a id="inr18650"></a>**inr18650** (datasheet): Samsung SDI, introduction of INR18650-25R: diameter 18.33 ± 0.07 mm, height 64.85 ± 0.15 mm, weight 45.0 g max, 43.8 g typical. <https://www.kiwiquads.co.nz/wp-content/uploads/INR18650-25R-datasheet.pdf>
- <a id="inr21700"></a>**inr21700** (datasheet): Samsung SDI, INR21700-40T specification (abridged): height 70.30 mm max, diameter 21.22 mm max, weight 70.0 g max. <https://cdn.simpower.co.nz/wp-content/uploads/2021/09/INR21700-40T.pdf>
- <a id="inr21700_estimate"></a>**inr21700_estimate** (estimate): what the INR21700-40T datasheet does not give: its minima and its typical weight. Estimate: a dealer's figures (21.15 ± 0.15 mm, 70.15 ± 0.2 mm) for the minima; the weight retailers give (66.8 g), under the datasheet's maximum <https://www.akkuteile.de/en/samsung-inr21700-40t-4000mah-35a-li-ion-battery-3-6v-3-7v_100811_3235>
- <a id="e522"></a>**e522** (datasheet): Energizer 522 (9 V, 6LR61): dimensions with their limits; typical weight 45.6 g. <https://elcodis.com/parts/2884384/522BP.html>, <https://dtsheet.com/doc/1429949/9v-energizer-522---energizer-technical-information>, <https://media.distrelec.com/Web/Downloads/ta/_e/fr522-9V_data_e.pdf>
- <a id="cr2032"></a>**cr2032** (datasheet): Energizer CR2032: dimensions with their limits; typical weight 3.0 g. <https://data.energizer.com/pdfs/cr2032.pdf>, <https://www.radiolocman.com/datasheet/pdf.html?di=169019>
- <a id="lr44"></a>**lr44** (datasheet): GP A76 (LR44): Ø11.60 +0/−0.30 mm, 5.40 +0/−0.40 mm, average weight 1.9 g. <https://manualmachine.com/gpbatteries/a76/9622182-datasheet>
- <a id="iso8734_ita"></a>**iso8734_ita** (standard table): ITA Fasteners, solid dowel pins, table according to ISO 8734: c per diameter, the nominal lengths with their limits, and which lengths each diameter is made in. <https://itafasteners.com/products-pins-solid-dowel.php>
- <a id="iso8734_ee"></a>**iso8734_ee** (standard table): Engineers Edge, ISO metric dowel pins per DIN EN ISO 8734: c per diameter and the length limits (±0.25 mm to 10 mm, ±0.5 mm to 50 mm, ±0.75 mm to 100 mm). Its m6 column prints +0.009 for d up to 3 mm and +0.021 for 16 mm, where ISO 286's m6 is +0.008 and +0.018 (Bossard, Fuller): the m6 values come from the ISO 286 tables. <https://www.engineersedge.com/hardware/iso_metric_dowel_pins_13805.htm>
- <a id="din6325"></a>**din6325** (standard table): OPAC and Fuller Fasteners, DIN 6325 (the German standard ISO 8734 replaced): the crowned end's radius r, about d, and the m6 limits per diameter (e.g. 6.004 to 6.012 mm). <https://www.opac.net/en/producto-165-din-6325>, <https://fullerfasteners.com/tech/din-6325-specifications-parallel-pins-with-round-end/>
- <a id="din6325_crown"></a>**din6325_crown** (datasheet): RS Components, steel parallel dowel pin to DIN 6325 (its 'crown' A), and Brighton-Best, metric DIN 6325 dowel pins (its Z2): the axial length of the crowned end per diameter, about d / 10 (6 mm: 0.6), the two tables alike; ITA Fasteners' legend names it the length of the round end. ISO 8734's own figure is not in a public table. <https://docs.rs-online.com/86e5/0900766b8145c44b.pdf>, <https://www.brightonbest.com/download/pds/PDS_Metric_DIN_6325_Hardened_and_Ground_Dowel_Pins.pdf>
- <a id="hole_chamfer"></a>**hole_chamfer** (handbook): Dowel hole design guides: a 0.2 to 0.4 mm chamfer at the entry of the receiving hole (Sentao), a 45 degree chamfer of 0.010 to 0.020 in (0.25 to 0.51 mm) so the pin starts straight (Somi). Design practice, not a standard: the block itself is Quincaillerie's own design. <https://sentaogroup.com/industrial-pins-and-dowel-pins-the-complete-guide-to-precision-positioning-components-in-modern-manufacturing/>, <https://www.somicustomparts.com/blog/How-to-Specify-O-Ring-Grooves-Keyways-and-Dowel-Pins-in-CNC-Drawings_b29870>
- <a id="pin_chamfer"></a>**pin_chamfer** (datasheet): Pinstructure, ISO 8734 hardened dowel pins: 15 degree chamfers, m6 tolerance band per diameter step. <https://www.pinstructure.com/ProductGrp/ISO8734-C1_Stainless_Hardened_Dowel_Pins>
- <a id="iso286_bossard"></a>**iso286_bossard** (standard table): Bossard, technical information F-082, ISO 286 tolerance fields: m6 (shafts), F8, H7 (holes) per diameter step. <https://www.bossard.com/-/media/bossard-group/website/documents/technical-resources/en/f-082-en.pdf>
- <a id="iso286_b42"></a>**iso286_b42** (standard table): ANSI B4.2 (the metric limits and fits of ISO 286), preferred shaft basis fits, table 14: the F8, G7 and H7 hole limits at 2, 3, 4, 5, 6, 8, 10, 12, 16 and 20 mm. G7's lower deviation also follows ISO 286's formula for G, 2.5 D^0.34 µm, from 3 mm up. <https://faculty.ksu.edu.sa/sites/default/files/2_-_n7h6_ansi_b4_2_fit.pdf>
- <a id="factory_pegs"></a>**factory_pegs** (datasheet): NVIDIA Factory (IsaacGymEnvs, BSD 3-Clause), asset table of the NIST task board's insertion parts: each peg at both ends of its tolerance ('tight' and 'loose': round 8 mm 7.995 and 7.986, rectangular 8 mm 8 x 7 and 7.964 x 6.910), its length (50 mm) and its hole (round 8 mm: 8.1; rectangular 8 mm: 8.1444 x 7.1340). The values only, read from the table. <https://github.com/isaac-sim/IsaacGymEnvs/blob/aeed298638a1f7b5421b38f5f3cc2d1079b6d9c3/assets/factory/yaml/factory_asset_info_insertion.yaml>
- <a id="industreal_pegs"></a>**industreal_pegs** (datasheet): NVIDIA IndustReal (IsaacGymEnvs, BSD 3-Clause), asset table and meshes of the same pegs: the holes are blind, 23 mm deep ('depth') in a part 28 mm high ('height'), the part 40 x 40 mm (its mesh's bounds). <https://github.com/isaac-sim/IsaacGymEnvs/blob/aeed298638a1f7b5421b38f5f3cc2d1079b6d9c3/assets/industreal/yaml/industreal_asset_info_pegs.yaml>, <https://github.com/isaac-sim/IsaacGymEnvs/tree/aeed298638a1f7b5421b38f5f3cc2d1079b6d9c3/assets/industreal/mesh/industreal_pegs>
- <a id="misumi_rgocg"></a>**misumi_rgocg** (datasheet): Misumi, precision rods RGOCG (S45C, g6): the length's tolerance, ±0.3 mm from 31 to 120 mm, and the end chamfer C0.5 for D 3 to 16. <https://in.misumi-ec.com/pdf/fa/2014/p2_307.pdf>
- <a id="iso286_g6"></a>**iso286_g6** (standard table): Simply Bearings and Misumi, ISO 286 shaft limits: g6 is -4 / -12 µm over 3 to 6 mm, -5 / -14 over 6 to 10, -6 / -17 over 10 to 18 (Factory's tight and loose round pegs are these limits). <https://simplybearings.co.uk/shop/Info-Pages-ISO-Limits/c4746_4779/index.html>, <https://uk.misumi-ec.com/files/images/techblog/1_general-tolerances/tolerance-tables-according-to-ji.pdf>
- <a id="misumi_ket"></a>**misumi_ket** (datasheet): Misumi, parallel keys KET (JIS B 1301): width B in h9 (4: 0/-0.030, 8: 0/-0.036, 12 and 16: 0/-0.043), thickness H (4: 0/-0.030, 7, 8 and 10: 0/-0.090) and the edge chamfer C (4: 0.16 to 0.25, 8: 0.25 to 0.40, 12 and 16: 0.40 to 0.60); Miki Pulley's excerpt of JIS B 1301 gives the same. <https://mx.misumi-ec.com/en/pdf/fa/2012/p2_0237.pdf>, <https://www.mikipulley.co.jp/EN/Services/Tech_data/tech03.html>
- <a id="misumi_key_length"></a>**misumi_key_length** (datasheet): Misumi, parallel keys: the length's tolerance, 0 / -0.25 mm from 31 to 50 mm. <https://de.misumi-ec.com/files/images/products/docs/machinekeys.pdf>

### Numbers that are not physical values

- `DEFAULT_LENGTH, DEFAULT_BOLT_LENGTH`: the length generated when none is asked for: a choice, among the standard lengths; M16 and M20 keep M12's proportions (a screw 3.3 times the diameter, a bolt 5.8 times), rounded to a standard length.
- `fasteners.under_head`: a part built without a sampler takes the middle of each range the tables give (bearing face, fillet, plain shank): the standards give limits only.
- `DEFAULT_PIN_LENGTH`: the length of a pin generated when none is asked for: three times its diameter, the nearest standard length (a pin of the default length stands half in its block).
- `DEFAULT_HOLE_CLASS`: the hole class of a block when none is asked for: F8, so that almost every pin goes in by hand.
- `BLOCK_SIDE, BLOCK_THICKNESS`: the block a pin goes into, 4 d square and 1.5 d thick: Quincaillerie's own design, not a standard part.
- `dowels.PIN_HULL_SIDES, HOLE_SECTORS`: collision resolution: the pin's hull is inside its circle by at most 0.008 % of its radius, the hole's sectors touch its circle.
- `variation.Sampler.pin (tolerance off)`: a pin with no tolerance drawn takes the middle of m6, a block the middle of its class: neither is made to its nominal size.
- `batteries.FLOOR_T`: the thickness of the holders' floor: Quincaillerie's own holder design.
- `variation.Sampler.peg (tolerance off)`: a peg with no tolerance drawn takes the middle of each class: g6, h9 and h11, the edge chamfer's range and the length's tolerance.
- `pegs.PEG_HULL_SIDES, HOLE_SECTORS`: collision resolution: a round peg's hull is inside its circle by at most 0.008 % of its radius, the hole's sectors touch its circle.
- `batteries.CONTACT_OFFSET, fasteners.CONTACT_OFFSET, dowels.CONTACT_OFFSET, pegs.CONTACT_OFFSET`: the distance at which contacts are generated: a simulation setting.
- `threads.TAPER_DEG, TAPER`: how the collision pieces of a thread overlap: a simulation setting, inside the drawn surface.
- `fits.SIM_FLOOR_MM`: the least clearance generated, so that the collision pieces can slide: a simulation setting (contract, docs/physics.md).
- `fasteners.DETAIL, SEG_DEG`: mesh resolution.
- `materials.MATERIALS`: render appearance (colour, roughness), not a physical property.
- `declared.DECLARED (wear, defect, physics spreads)`: how much instances vary where no source gives a spread: declared and tested in docs/variation.md, estimates by construction.
<!-- sources: end -->
