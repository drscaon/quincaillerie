"""Where every physical value of Quincaillerie comes from (PRV-33).

Each value that describes the real world (a dimension, a tolerance, a mass, a voltage, a density, a
friction, a stiffness) names its source: a public table of a standard, a manufacturer's datasheet, an
engineering handbook, or, where none was found, an estimate with what it rests on. Where the source
gives a range (a tolerance, a minimum and a maximum), the value and what the generator draws around it
must lie within it; tests/test_sources.py checks both, and that no value is left without a source.

The standards themselves (ISO 4017, ISO 4014, ISO 4762, ISO 4032, ISO 7089, ISO 965-1, ISO 4753, ISO 8734, ISO 286,
JIS B 1301, IEC 60086-2) were not consulted:
the values come from the public tables and datasheets below, which reproduce them.

    python -m quincaillerie.sources     # the tables of docs/sources.md
"""

from __future__ import annotations

from dataclasses import dataclass

from . import batteries, fits, variation
from .catalog import (
    BOLT,
    CAP_SCREW,
    CELL_MIN,
    CELLS,
    HOLE_CHAMFER_MM,
    HOLE_LIMITS,
    LENGTH_TOLERANCE,
    LENGTHS,
    METRIC,
    PEG_G6,
    PEG_HOLE_DEPTH,
    PEG_HOLE_HEIGHT,
    PEG_HOLE_SIDE,
    PEG_LENGTH,
    PIN_CHAMFER_DEG,
    PIN_LENGTH_TOLERANCE,
    PIN_LENGTHS,
    PIN_M6,
    PINS,
    RECT_PEG_LENGTH_TOL,
    RECT_PEGS,
    ROUND_PEG_CHAMFER,
    ROUND_PEG_LENGTH_TOL,
    ROUND_PEGS,
    TOLERANCES,
    UNDER_HEAD,
)

KINDS = ("standard table", "datasheet", "handbook", "estimate")


@dataclass(frozen=True)
class Source:
    kind: str  # one of KINDS
    title: str
    urls: tuple = ()
    note: str = ""  # for an estimate: what it rests on


SOURCES = {
    "iso4017": Source(
        "standard table",
        "Westfield Fasteners, ISO 4017 hex head set screw specification: table 1 (pitch, s, k, product grade A) "
        "and table 3 (length tolerances)",
        ("https://westfieldfasteners.co.uk/Standards/ScrewBolt-HexHd4017-M-THRfull.pdf",),
    ),
    "jisb1180": Source(
        "standard table",
        "Miki Pulley, hexagon bolts, excerpt from JIS B 1180 (part grade A, the ISO 4014 and ISO 4017 heads): b "
        "(reference, l up to 125 mm), ds, dw, c, r, and the nominal lengths with ls min and lg max; "
        "lg max = l - b, ls min = lg max - 5 P",
        ("https://mikipulley.co.jp/EN/Services/Tech_data/tech09.html",),
    ),
    "jisb1176": Source(
        "standard table",
        "Misumi, hexagon socket head cap screws, excerpts from JIS B 1176 (which corresponds to ISO 4762:2004): b, "
        "dk, k, s (8.8 and 10.9; 12.9), t, w, v, dw, ds, and the nominal lengths with ls min and lg max "
        "(lg max = l - b, ls min = lg max - 5 P; shorter lengths threaded to the head); lengths per size checked "
        "against Engineers Edge's ISO 4762 table. The length tolerance is the product grade A one, as for ISO 4017; "
        "for M16 and M20 the lengths stop at 150 mm, the longest that tolerance table covers (the tables go on to "
        "160 and 200 mm)",
        (
            "https://hu.misumi-ec.com/pdf/fa/2014/P2_1891-1892_F80_EN.pdf",
            "https://engineersedge.com/iso_socket_head_screw.htm",
        ),
    ),
    "iso965_grade5": Source(
        "handbook",
        "Machinery's Handbook, 31st edition, pitch-diameter tolerances of external metric threads, Td2 by grade "
        "(ISO 965-1): grade 5 is 0.8 of grade 6 in every row (e.g. 0.200 / 0.250, 0.224 / 0.280 mm); 5g6g is a "
        "grade 5 pitch diameter in position g, the class ISO 4762 asks for property class 12.9",
        (
            "https://online.flippingbook.com/view/954046886/656",
            "https://amesweb.info/Fasteners/Screws/Metric-Hexagon-Socket-Head-Cap-Screw-Dimensions.aspx",
        ),
    ),
    "iso4014_westfield": Source(
        "standard table",
        "Westfield Fasteners, ISO 4014 partly threaded hex bolts: table 1 (b, c, da, dw, r)",
        ("https://www.westfieldfasteners.co.uk/Standards/ScrewBolt-HexHd4014-M-THRpart.pdf",),
    ),
    "tip_chamfer": Source(
        "estimate",
        "the chamfer at the tip of a screw or bolt",
        note="the standard for the ends of threaded parts (ISO 4753) is not public, and the tables used here give "
        "no size for the chamfer; Quincaillerie cuts it from the thread's minor to its major diameter over one "
        "pitch",
    ),
    "fillet_shape": Source(
        "estimate",
        "the shape of the fillet under the head",
        note="the tables give its radius r (r min, and r max = (da max - d) / 2), not its curve; a straight line "
        "from the bearing face to the shank stands for the arc",
    ),
    "iso4032": Source(
        "standard table",
        "Böllhoff, ISO 4032 hexagon nuts, steel 10, data sheet (m min and max, s min and max)",
        ("https://eshop-ro.boellhoff.com/out/media/pdf/ISO_4032_Stahl_10___en.pdf",),
    ),
    "iso7089": Source(
        "standard table",
        "AMES, metric flat washer dimensions chart, after ISO 7089:2000 (d1, d2, h with their limits)",
        ("https://amesweb.info/Fasteners/Washers/Standard-Metric-Flat-Washer-Sizes-Dimensions-Chart.aspx",),
    ),
    "iso965": Source(
        "handbook",
        "Machinery's Handbook, 31st edition, ISO metric threads: fundamental deviations (es g = −(15 + 11 P) µm, "
        "EI H = 0) and the grade ratios (TD2 grade 6 = 1.32 Td2(6)); Td2 = 90 P^0.4 d^0.1 µm checked against "
        "RoyMech's M20 6g example (170 µm; the formula gives 171)",
        (
            "https://online.flippingbook.com/view/954046886/678/",
            "https://online.flippingbook.com/view/954046886/656",
            "https://roymech.org/Useful_Tables/Screws/Thread_tol.html",
        ),
    ),
    "steel": Source(
        "handbook",
        "Engineering ToolBox, metals and alloys densities: steel 7850 kg/m³, stainless steel 7480 to 8000",
        ("https://www.engineeringtoolbox.com/metal-alloys-densities-d_50.html",),
    ),
    "alloys": Source(
        "handbook",
        "Project Materials, metal density chart: stainless steel 304 7930 kg/m³, brass 8.5 g/cm³",
        (
            "https://blog.projectmaterials.com/steel/density-of-metals",
            "https://blog.projectmaterials.com/category/products/steel/density-of-metals/",
        ),
    ),
    "friction_classes": Source(
        "handbook",
        "Bossard technical data F-044, friction coefficient classes of VDI 2230 (2015) for screw joints, "
        "thread and bearing face (µG, µK): A 0.04 to 0.10, B 0.08 to 0.16, C 0.14 to 0.24, D 0.20 to 0.35, "
        "E 0.30 and above; black tempered, phosphated and galvanic zinc surfaces with oil or as delivered B; "
        "bright metal as delivered (lightly oiled) C; galvanic zinc unlubricated C; austenitic steel with oil "
        "D, unlubricated E",
        (
            "https://www.bossard.com.cn/-/media/bossard-group/website/documents/technical-resources/en/f-044-en.pdf",
            "https://amesweb.info/Screws/bolt-screw-friction-coefficient-table.aspx",
        ),
    ),
    "friction_class_estimate": Source(
        "estimate",
        "friction class of brass, the top of class E, and how rust and dirt raise friction",
        note="brass is not in the VDI 2230 table: it takes the classes of bright steel (C as delivered, B "
        "oiled); class E has no upper limit, 0.45 is the highest drawn; rust (up to ×1.72) and dirt (up to "
        "×1.24) raise the class value, within 0.6: the table covers clean parts only",
    ),
    "music_wire": Source(
        "handbook",
        "Master Spring, properties of spring materials: music wire ASTM A228, modulus in torsion 79.3 GPa",
        ("https://www.masterspring.com/wp-content/uploads/2021/12/properties_of_materials.pdf",),
    ),
    "abs": Source(
        "datasheet",
        "ABS technical data sheet: density 1.04 to 1.06 g/cm³ (ISO 1183)",
        ("https://cdn.shopify.com/s/files/1/0811/4978/8498/files/ABS_Technical_Data_Sheet.pdf",),
    ),
    "plastic_friction": Source(
        "estimate",
        "friction of a cell's label and can on an ABS holder",
        note="a typical dry plastic-on-metal friction; no measurement or table was consulted",
    ),
    "holder_design": Source(
        "estimate",
        "a holder's contact force and its spring's compression when the cell is in",
        note="the order of magnitude of coil-spring and leaf-clip battery contacts; no holder datasheet was "
        "consulted. The holders are Quincaillerie's own design, not a product",
    ),
    "cell_nub": Source(
        "estimate",
        "the size of a cell's + button where its datasheet gives none, or only a bound",
        note="from photographs of the cells; within the datasheet's bounds where it gives them",
    ),
    "e92": Source(
        "datasheet",
        "Energizer EN92 (AAA, LR03): dimensions with their limits, typical weight 11.5 g",
        ("https://data.energizer.com/pdfs/EN92EU0126.pdf",),
    ),
    "e91": Source(
        "datasheet",
        "Energizer EN91 (AA, LR6): dimensions with their limits; typical weight 23.0 g (E91)",
        ("https://www.farnell.com/datasheets/1820701.pdf", "https://www.farnell.com/datasheets/1571853.pdf"),
    ),
    "e93": Source(
        "datasheet",
        "Energizer EN93 (C, LR14): dimensions with their limits, typical weight 66.2 g",
        ("https://assets.rs-online.com/v1698850124/Datasheets/8c7d1b3f002ec64ffb1a006ef4798df6.pdf",),
    ),
    "e95": Source(
        "datasheet",
        "Energizer EN95 (D, LR20): dimensions with their limits; typical weight 139 g (Max Plus EP95)",
        ("https://files.batteryjunction.com/frontend/files/EN95.pdf", "https://data.energizer.com/pdfs/ep95.pdf"),
    ),
    "el123": Source(
        "datasheet",
        "Energizer 123 (EL123AP, CR17345): dimensions with their limits; typical weight 16.5 g",
        (
            "https://www.farnell.com/datasheets/1820684.pdf",
            "https://cdn.shopify.com/s/files/1/0481/9678/0183/files/123.pdf",
        ),
    ),
    "inr18650": Source(
        "datasheet",
        "Samsung SDI, introduction of INR18650-25R: diameter 18.33 ± 0.07 mm, height 64.85 ± 0.15 mm, weight "
        "45.0 g max, 43.8 g typical",
        ("https://www.kiwiquads.co.nz/wp-content/uploads/INR18650-25R-datasheet.pdf",),
    ),
    "inr21700": Source(
        "datasheet",
        "Samsung SDI, INR21700-40T specification (abridged): height 70.30 mm max, diameter 21.22 mm max, "
        "weight 70.0 g max",
        ("https://cdn.simpower.co.nz/wp-content/uploads/2021/09/INR21700-40T.pdf",),
    ),
    "inr21700_estimate": Source(
        "estimate",
        "what the INR21700-40T datasheet does not give: its minima and its typical weight",
        ("https://www.akkuteile.de/en/samsung-inr21700-40t-4000mah-35a-li-ion-battery-3-6v-3-7v_100811_3235",),
        note="a dealer's figures (21.15 ± 0.15 mm, 70.15 ± 0.2 mm) for the minima; the weight retailers give "
        "(66.8 g), under the datasheet's maximum",
    ),
    "e522": Source(
        "datasheet",
        "Energizer 522 (9 V, 6LR61): dimensions with their limits; typical weight 45.6 g",
        (
            "https://elcodis.com/parts/2884384/522BP.html",
            "https://dtsheet.com/doc/1429949/9v-energizer-522---energizer-technical-information",
            "https://media.distrelec.com/Web/Downloads/ta/_e/fr522-9V_data_e.pdf",
        ),
    ),
    "cr2032": Source(
        "datasheet",
        "Energizer CR2032: dimensions with their limits; typical weight 3.0 g",
        ("https://data.energizer.com/pdfs/cr2032.pdf", "https://www.radiolocman.com/datasheet/pdf.html?di=169019"),
    ),
    "lr44": Source(
        "datasheet",
        "GP A76 (LR44): Ø11.60 +0/−0.30 mm, 5.40 +0/−0.40 mm, average weight 1.9 g",
        ("https://manualmachine.com/gpbatteries/a76/9622182-datasheet",),
    ),
    "iso8734_ita": Source(
        "standard table",
        "ITA Fasteners, solid dowel pins, table according to ISO 8734: c per diameter, the nominal lengths with "
        "their limits, and which lengths each diameter is made in",
        ("https://itafasteners.com/products-pins-solid-dowel.php",),
    ),
    "iso8734_ee": Source(
        "standard table",
        "Engineers Edge, ISO metric dowel pins per DIN EN ISO 8734: c per diameter and the length limits (±0.25 mm "
        "to 10 mm, ±0.5 mm to 50 mm, ±0.75 mm to 100 mm). Its m6 column prints +0.009 for d up to 3 mm and "
        "+0.021 for 16 mm, where ISO 286's m6 is +0.008 and +0.018 (Bossard, Fuller): the m6 values come from "
        "the ISO 286 tables",
        ("https://www.engineersedge.com/hardware/iso_metric_dowel_pins_13805.htm",),
    ),
    "din6325": Source(
        "standard table",
        "OPAC and Fuller Fasteners, DIN 6325 (the German standard ISO 8734 replaced): the crowned end's radius r, "
        "about d, and the m6 limits per diameter (e.g. 6.004 to 6.012 mm)",
        (
            "https://www.opac.net/en/producto-165-din-6325",
            "https://fullerfasteners.com/tech/din-6325-specifications-parallel-pins-with-round-end/",
        ),
    ),
    "din6325_crown": Source(
        "datasheet",
        "RS Components, steel parallel dowel pin to DIN 6325 (its 'crown' A), and Brighton-Best, metric DIN 6325 "
        "dowel pins (its Z2): the axial length of the crowned end per diameter, about d / 10 (6 mm: 0.6), the two "
        "tables alike; ITA Fasteners' legend names it the length of the round end. ISO 8734's own figure is not "
        "in a public table",
        (
            "https://docs.rs-online.com/86e5/0900766b8145c44b.pdf",
            "https://www.brightonbest.com/download/pds/PDS_Metric_DIN_6325_Hardened_and_Ground_Dowel_Pins.pdf",
        ),
    ),
    "hole_chamfer": Source(
        "handbook",
        "Dowel hole design guides: a 0.2 to 0.4 mm chamfer at the entry of the receiving hole (Sentao), a 45 degree "
        "chamfer of 0.010 to 0.020 in (0.25 to 0.51 mm) so the pin starts straight (Somi). Design practice, not a "
        "standard: the block itself is Quincaillerie's own design",
        (
            "https://sentaogroup.com/industrial-pins-and-dowel-pins-the-complete-guide-to-precision-positioning-components-in-modern-manufacturing/",
            "https://www.somicustomparts.com/blog/How-to-Specify-O-Ring-Grooves-Keyways-and-Dowel-Pins-in-CNC-Drawings_b29870",
        ),
    ),
    "pin_chamfer": Source(
        "datasheet",
        "Pinstructure, ISO 8734 hardened dowel pins: 15 degree chamfers, m6 tolerance band per diameter step",
        ("https://www.pinstructure.com/ProductGrp/ISO8734-C1_Stainless_Hardened_Dowel_Pins",),
    ),
    "iso286_bossard": Source(
        "standard table",
        "Bossard, technical information F-082, ISO 286 tolerance fields: m6 (shafts), F8, H7 (holes) per diameter step",
        ("https://www.bossard.com/-/media/bossard-group/website/documents/technical-resources/en/f-082-en.pdf",),
    ),
    "iso286_b42": Source(
        "standard table",
        "ANSI B4.2 (the metric limits and fits of ISO 286), preferred shaft basis fits, table 14: the F8, G7 and "
        "H7 hole limits at 2, 3, 4, 5, 6, 8, 10, 12, 16 and 20 mm. G7's lower deviation also follows ISO 286's "
        "formula for G, 2.5 D^0.34 µm, from 3 mm up",
        ("https://faculty.ksu.edu.sa/sites/default/files/2_-_n7h6_ansi_b4_2_fit.pdf",),
    ),
    "factory_pegs": Source(
        "datasheet",
        "NVIDIA Factory (IsaacGymEnvs, BSD 3-Clause), asset table of the NIST task board's insertion parts: each "
        "peg at both ends of its tolerance ('tight' and 'loose': round 8 mm 7.995 and 7.986, rectangular 8 mm "
        "8 x 7 and 7.964 x 6.910), its length (50 mm) and its hole (round 8 mm: 8.1; rectangular 8 mm: 8.1444 "
        "x 7.1340). The values only, read from the table",
        (
            "https://github.com/isaac-sim/IsaacGymEnvs/blob/aeed298638a1f7b5421b38f5f3cc2d1079b6d9c3/assets/factory/yaml/factory_asset_info_insertion.yaml",
        ),
    ),
    "industreal_pegs": Source(
        "datasheet",
        "NVIDIA IndustReal (IsaacGymEnvs, BSD 3-Clause), asset table and meshes of the same pegs: the holes are "
        "blind, 23 mm deep ('depth') in a part 28 mm high ('height'), the part 40 x 40 mm (its mesh's bounds)",
        (
            "https://github.com/isaac-sim/IsaacGymEnvs/blob/aeed298638a1f7b5421b38f5f3cc2d1079b6d9c3/assets/industreal/yaml/industreal_asset_info_pegs.yaml",
            "https://github.com/isaac-sim/IsaacGymEnvs/tree/aeed298638a1f7b5421b38f5f3cc2d1079b6d9c3/assets/industreal/mesh/industreal_pegs",
        ),
    ),
    "misumi_rgocg": Source(
        "datasheet",
        "Misumi, precision rods RGOCG (S45C, g6): the length's tolerance, ±0.3 mm from 31 to 120 mm, and the "
        "end chamfer C0.5 for D 3 to 16",
        ("https://in.misumi-ec.com/pdf/fa/2014/p2_307.pdf",),
    ),
    "iso286_g6": Source(
        "standard table",
        "Simply Bearings and Misumi, ISO 286 shaft limits: g6 is -4 / -12 µm over 3 to 6 mm, -5 / -14 over 6 "
        "to 10, -6 / -17 over 10 to 18 (Factory's tight and loose round pegs are these limits)",
        (
            "https://simplybearings.co.uk/shop/Info-Pages-ISO-Limits/c4746_4779/index.html",
            "https://uk.misumi-ec.com/files/images/techblog/1_general-tolerances/tolerance-tables-according-to-ji.pdf",
        ),
    ),
    "misumi_ket": Source(
        "datasheet",
        "Misumi, parallel keys KET (JIS B 1301): width B in h9 (4: 0/-0.030, 8: 0/-0.036, 12 and 16: "
        "0/-0.043), thickness H (4: 0/-0.030, 7, 8 and 10: 0/-0.090) and the edge chamfer C (4: 0.16 to 0.25, "
        "8: 0.25 to 0.40, 12 and 16: 0.40 to 0.60); Miki Pulley's excerpt of JIS B 1301 gives the same",
        (
            "https://mx.misumi-ec.com/en/pdf/fa/2012/p2_0237.pdf",
            "https://www.mikipulley.co.jp/EN/Services/Tech_data/tech03.html",
        ),
    ),
    "misumi_key_length": Source(
        "datasheet",
        "Misumi, parallel keys: the length's tolerance, 0 / -0.25 mm from 31 to 50 mm",
        ("https://de.misumi-ec.com/files/images/products/docs/machinekeys.pdf",),
    ),
}

CELL_SOURCE = {
    "AAA": "e92",
    "AA": "e91",
    "C": "e93",
    "D": "e95",
    "CR123A": "el123",
    "18650": "inr18650",
    "21700": "inr21700",
    "9V": "e522",
    "CR2032": "cr2032",
    "LR44": "lr44",
}


@dataclass(frozen=True)
class Value:
    path: str  # where it is in the code: METRIC.M8.s, CELLS.AA.mass
    value: float
    unit: str
    source: str  # a key of SOURCES
    low: float | None = None  # the range the source gives, when it gives one
    high: float | None = None


def _fasteners() -> list[Value]:
    out = []
    for size, m in METRIC.items():
        t = TOLERANCES[size]
        out += [
            Value(f"METRIC.{size}.d", m["d"], "mm", "iso4017"),
            Value(f"METRIC.{size}.P", m["P"], "mm", "iso4017"),
            Value(f"METRIC.{size}.s", m["s"], "mm", "iso4017", t["s_min"], m["s"]),
            Value(f"METRIC.{size}.k", m["k"], "mm", "iso4017", t["k_min"], t["k_max"]),
            Value(f"METRIC.{size}.m", m["m"], "mm", "iso4032", t["m_min"], m["m"]),
            Value(f"METRIC.{size}.washer.d1", m["washer"][0], "mm", "iso7089"),
            Value(f"METRIC.{size}.washer.d2", m["washer"][1], "mm", "iso7089"),
            Value(f"METRIC.{size}.washer.h", m["washer"][2], "mm", "iso7089", *t["washer_h"]),
            Value(f"TOLERANCES.{size}.s_min", t["s_min"], "mm", "iso4017"),
            Value(f"TOLERANCES.{size}.k_min", t["k_min"], "mm", "iso4017"),
            Value(f"TOLERANCES.{size}.k_max", t["k_max"], "mm", "iso4017"),
            Value(f"TOLERANCES.{size}.m_min", t["m_min"], "mm", "iso4032"),
            Value(f"TOLERANCES.{size}.washer_h.min", t["washer_h"][0], "mm", "iso7089"),
            Value(f"TOLERANCES.{size}.washer_h.max", t["washer_h"][1], "mm", "iso7089"),
        ]
        if "nut_s_min" in t:
            out.append(Value(f"TOLERANCES.{size}.nut_s_min", t["nut_s_min"], "mm", "iso4032"))
    for size, u in UNDER_HEAD.items():
        out += [
            Value(f"UNDER_HEAD.{size}.dw_min", u["dw_min"], "mm", "jisb1180"),
            Value(f"UNDER_HEAD.{size}.c.min", u["c"][0], "mm", "jisb1180"),
            Value(f"UNDER_HEAD.{size}.c.max", u["c"][1], "mm", "jisb1180"),
            Value(f"UNDER_HEAD.{size}.r_min", u["r_min"], "mm", "jisb1180"),
            Value(f"UNDER_HEAD.{size}.da_max", u["da_max"], "mm", "iso4014_westfield"),
        ]
    for size, c in CAP_SCREW.items():
        out += [
            Value(f"CAP_SCREW.{size}.socket", c["socket"], "mm", "jisb1176", None, c["s"][0]),
            Value(f"CAP_SCREW.{size}.b", c["b"], "mm", "jisb1176"),
            Value(f"CAP_SCREW.{size}.dk.min", c["dk"][0], "mm", "jisb1176"),
            Value(f"CAP_SCREW.{size}.dk.max", c["dk"][1], "mm", "jisb1176"),
            Value(f"CAP_SCREW.{size}.k.min", c["k"][0], "mm", "jisb1176"),
            Value(f"CAP_SCREW.{size}.k.max", c["k"][1], "mm", "jisb1176", None, METRIC[size]["d"]),
            Value(f"CAP_SCREW.{size}.s.min", c["s"][0], "mm", "jisb1176"),
            Value(f"CAP_SCREW.{size}.s.max_8.8_10.9", c["s"][1], "mm", "jisb1176"),
            Value(f"CAP_SCREW.{size}.s.max_12.9", c["s"][2], "mm", "jisb1176"),
            Value(f"CAP_SCREW.{size}.t_min", c["t_min"], "mm", "jisb1176"),
            Value(f"CAP_SCREW.{size}.w_min", c["w_min"], "mm", "jisb1176"),
            Value(f"CAP_SCREW.{size}.v_max", c["v_max"], "mm", "jisb1176"),
            Value(f"CAP_SCREW.{size}.dw_min", c["dw_min"], "mm", "jisb1176", None, c["dk"][0]),
            Value(f"CAP_SCREW.{size}.ds_min", c["ds_min"], "mm", "jisb1176", None, METRIC[size]["d"]),
            Value(f"CAP_SCREW.{size}.full_to", c["full_to"], "mm", "jisb1176"),
        ]
        out += [Value(f"CAP_SCREW.{size}.lengths.{length}", length, "mm", "jisb1176") for length in c["lengths"]]
    for size, b in BOLT.items():
        out += [
            Value(f"BOLT.{size}.b", b["b"], "mm", "jisb1180"),
            Value(f"BOLT.{size}.ds_min", b["ds_min"], "mm", "jisb1180", None, METRIC[size]["d"]),
        ]
        out += [Value(f"BOLT.{size}.lengths.{length}", length, "mm", "jisb1180") for length in b["lengths"]]
    out += [Value(f"LENGTHS.{length}", length, "mm", "iso4017") for length in LENGTHS]
    out += [Value(f"LENGTH_TOLERANCE.{longest}", tol, "mm", "iso4017") for longest, tol in LENGTH_TOLERANCE]
    return out


def _cells() -> list[Value]:
    out = []
    for fmt, c in CELLS.items():
        src, low = CELL_SOURCE[fmt], CELL_MIN[fmt]
        for dim in ("d", "L", "W", "T", "h"):
            if dim in c:
                minimum = low[f"{dim}_min"]
                lo_src = "inr21700_estimate" if fmt == "21700" else src
                out.append(Value(f"CELLS.{fmt}.{dim}", c[dim], "mm", src, minimum, c[dim]))
                out.append(Value(f"CELL_MIN.{fmt}.{dim}_min", minimum, "mm", lo_src))
        out.append(Value(f"CELLS.{fmt}.volts", c["volts"], "V", src))
        mass_src = "inr21700_estimate" if fmt == "21700" else src
        top = {"18650": 45.0, "21700": 70.0}.get(fmt)
        out.append(Value(f"CELLS.{fmt}.mass", c["mass"], "g", mass_src, 0.0 if top else None, top))
        if "nub_d" in c:
            # the datasheets give the largest + button and its least height; the flat-top cells, neither
            nub = {"AAA": (3.8, 0.8), "AA": (5.5, 1.0), "C": (7.5, 1.5), "D": (9.5, 1.5), "CR123A": (None, 1.0)}
            d_max, h_min = nub.get(fmt, (None, None))
            out.append(Value(f"CELLS.{fmt}.nub_d", c["nub_d"], "mm", src if d_max else "cell_nub", 0.0, d_max))
            out.append(Value(f"CELLS.{fmt}.nub_h", c["nub_h"], "mm", src if h_min else "cell_nub", h_min))
        out.append(Value(f"CELLS.{fmt}.F", c["F"], "N", "holder_design"))
        if "pre" in c:
            out.append(Value(f"CELLS.{fmt}.pre", c["pre"], "mm", "holder_design"))
    return out


def _materials() -> list[Value]:
    out = [
        Value("variation.STEEL_DENSITY", variation.STEEL_DENSITY, "kg/m³", "steel"),
        Value("variation.DENSITY.stainless_a2", variation.DENSITY["stainless_a2"], "kg/m³", "alloys", 7480, 8000),
        Value("variation.DENSITY.brass", variation.DENSITY["brass"], "kg/m³", "alloys"),
        Value("batteries.G_STEEL", batteries.G_STEEL / 1e9, "GPa", "music_wire"),
        Value("batteries.ABS_DENSITY", batteries.ABS_DENSITY, "kg/m³", "abs", 1040, 1060),
        Value("batteries.FRICTION", batteries.FRICTION, "", "plastic_friction"),
    ]
    for finish, mu in variation.FRICTION.items():  # the middle of the class as delivered
        lo, hi = variation.friction_window(finish)
        src = "friction_class_estimate" if finish == "brass" or hi == variation.FRICTION_E_MAX else "friction_classes"
        out.append(Value(f"variation.FRICTION.{finish}", mu, "", src, lo, hi))
    return out


def _threads() -> list[Value]:
    return [
        Value("fits: es of a g thread, constant", 15.0, "µm", "iso965"),
        Value("fits: es of a g thread, per mm of pitch", 11.0, "µm", "iso965"),
        Value("fits: Td2 grade 6, factor", 90.0, "µm", "iso965"),
        Value("fits: TD2 grade 6 / Td2 grade 6", 1.32, "", "iso965"),
        Value("fits.GRADE_5_RATIO", fits.GRADE_5_RATIO, "", "iso965_grade5"),
        *[Value(f"fits.DIAMETER_STEPS.{lo}-{hi}", hi, "mm", "iso965") for lo, hi in fits.DIAMETER_STEPS],
    ]


def _dowels() -> list[Value]:
    out = []
    for d, p in PINS.items():
        out += [
            Value(f"PINS.{d}.c", p["c"], "mm", "iso8734_ita"),
            Value(f"PINS.{d}.crown", p["crown"], "mm", "din6325_crown"),
            Value(f"PINS.{d}.lengths.min", p["lengths"][0], "mm", "iso8734_ita"),
            Value(f"PINS.{d}.lengths.max", p["lengths"][1], "mm", "iso8734_ita"),
        ]
    out.append(Value("PIN_CHAMFER_DEG", PIN_CHAMFER_DEG, "°", "pin_chamfer"))
    out.append(Value("HOLE_CHAMFER_MM.min", HOLE_CHAMFER_MM[0], "mm", "hole_chamfer"))
    out.append(Value("HOLE_CHAMFER_MM.max", HOLE_CHAMFER_MM[1], "mm", "hole_chamfer"))
    out.append(Value("dowels.crown_radius / d", 1.0, "", "din6325"))
    out += [Value(f"PIN_LENGTHS.{length}", length, "mm", "iso8734_ita") for length in PIN_LENGTHS]
    out += [Value(f"PIN_LENGTH_TOLERANCE.{longest}", tol, "mm", "iso8734_ee") for longest, tol in PIN_LENGTH_TOLERANCE]
    for (lo, hi), (ei, es) in PIN_M6.items():
        out += [
            Value(f"PIN_M6.{lo}-{hi}.lower", ei, "µm", "iso286_bossard"),
            Value(f"PIN_M6.{lo}-{hi}.upper", es, "µm", "iso286_bossard"),
        ]
    for hole_class, limits in HOLE_LIMITS.items():
        src = "iso286_b42" if hole_class == "G7" else "iso286_bossard"
        for (lo, hi), (ei, es) in limits.items():
            out += [
                Value(f"HOLE_LIMITS.{hole_class}.{lo}-{hi}.lower", ei, "µm", src),
                Value(f"HOLE_LIMITS.{hole_class}.{lo}-{hi}.upper", es, "µm", src),
            ]
    return out


def _pegs() -> list[Value]:
    out = []
    for d, p in ROUND_PEGS.items():
        out.append(Value(f"ROUND_PEGS.{d}.hole", p["hole"], "mm", "factory_pegs"))
    for d, p in RECT_PEGS.items():
        out += [
            Value(f"RECT_PEGS.{d}.b", p["b"], "mm", "factory_pegs"),
            Value(f"RECT_PEGS.{d}.h", p["h"], "mm", "factory_pegs"),
            Value(f"RECT_PEGS.{d}.b_tol", p["b_tol"], "mm", "misumi_ket"),
            Value(f"RECT_PEGS.{d}.h_tol", p["h_tol"], "mm", "misumi_ket"),
            Value(f"RECT_PEGS.{d}.c.min", p["c"][0], "mm", "misumi_ket"),
            Value(f"RECT_PEGS.{d}.c.max", p["c"][1], "mm", "misumi_ket"),
            Value(f"RECT_PEGS.{d}.hole.width", p["hole"][0], "mm", "factory_pegs"),
            Value(f"RECT_PEGS.{d}.hole.thickness", p["hole"][1], "mm", "factory_pegs"),
        ]
    for (lo, hi), (ei, es) in PEG_G6.items():
        out += [
            Value(f"PEG_G6.{lo}-{hi}.lower", ei, "µm", "iso286_g6"),
            Value(f"PEG_G6.{lo}-{hi}.upper", es, "µm", "iso286_g6"),
        ]
    out += [
        Value("PEG_LENGTH", PEG_LENGTH, "mm", "factory_pegs"),
        Value("ROUND_PEG_LENGTH_TOL", ROUND_PEG_LENGTH_TOL, "mm", "misumi_rgocg"),
        Value("RECT_PEG_LENGTH_TOL.lower", RECT_PEG_LENGTH_TOL[0], "mm", "misumi_key_length"),
        Value("RECT_PEG_LENGTH_TOL.upper", RECT_PEG_LENGTH_TOL[1], "mm", "misumi_key_length"),
        Value("ROUND_PEG_CHAMFER", ROUND_PEG_CHAMFER, "mm", "misumi_rgocg"),
        Value("PEG_HOLE_SIDE", PEG_HOLE_SIDE, "mm", "industreal_pegs"),
        Value("PEG_HOLE_HEIGHT", PEG_HOLE_HEIGHT, "mm", "industreal_pegs"),
        Value("PEG_HOLE_DEPTH", PEG_HOLE_DEPTH, "mm", "industreal_pegs"),
    ]
    return out


def values() -> list[Value]:
    """Every physical value of the generator, with its source."""
    return _fasteners() + _cells() + _materials() + _threads() + _dowels() + _pegs()


# Numbers in the code that are not about the real world, and so have no source: what they are.
NOT_PHYSICAL = {
    "DEFAULT_LENGTH, DEFAULT_BOLT_LENGTH": "the length generated when none is asked for: a choice, among the "
    "standard lengths; M16 and M20 keep M12's proportions (a screw 3.3 times the diameter, a bolt 5.8 times), "
    "rounded to a standard length",
    "fasteners.under_head": "a part built without a sampler takes the middle of each range the tables give "
    "(bearing face, fillet, plain shank): the standards give limits only",
    "DEFAULT_PIN_LENGTH": "the length of a pin generated when none is asked for: three times its diameter, "
    "the nearest standard length (a pin of the default length stands half in its block)",
    "DEFAULT_HOLE_CLASS": "the hole class of a block when none is asked for: F8, so that almost every pin goes in "
    "by hand",
    "BLOCK_SIDE, BLOCK_THICKNESS": "the block a pin goes into, 4 d square and 1.5 d thick: Quincaillerie's own "
    "design, not a standard part",
    "dowels.PIN_HULL_SIDES, HOLE_SECTORS": "collision resolution: the pin's hull is inside its circle by at most "
    "0.008 % of its radius, the hole's sectors touch its circle",
    "variation.Sampler.pin (tolerance off)": "a pin with no tolerance drawn takes the middle of m6, a block the "
    "middle of its class: neither is made to its nominal size",
    "batteries.FLOOR_T": "the thickness of the holders' floor: Quincaillerie's own holder design",
    "variation.Sampler.peg (tolerance off)": "a peg with no tolerance drawn takes the middle of each class: g6, "
    "h9 and h11, the edge chamfer's range and the length's tolerance",
    "pegs.PEG_HULL_SIDES, HOLE_SECTORS": "collision resolution: a round peg's hull is inside its circle by at "
    "most 0.008 % of its radius, the hole's sectors touch its circle",
    "batteries.CONTACT_OFFSET, fasteners.CONTACT_OFFSET, dowels.CONTACT_OFFSET, pegs.CONTACT_OFFSET": (
        "the distance at which contacts are generated: a simulation setting"
    ),
    "threads.TAPER_DEG, TAPER": "how the collision pieces of a thread overlap: a simulation setting, inside "
    "the drawn surface",
    "fits.SIM_FLOOR_MM": "the least clearance generated, so that the collision pieces can slide: a simulation "
    "setting (contract, docs/physics.md)",
    "fasteners.DETAIL, SEG_DEG": "mesh resolution",
    "materials.MATERIALS": "render appearance (colour, roughness), not a physical property",
    "declared.DECLARED (wear, defect, physics spreads)": "how much instances vary where no source gives a "
    "spread: declared and tested in docs/variation.md, estimates by construction",
}


def _fmt(x) -> str:
    return "" if x is None else f"{x:g}"


def table() -> str:
    """The Markdown tables of docs/sources.md."""
    out = ["| Value | | Unit | Range the source gives | Source |", "|---|---|---|---|---|"]
    for v in values():
        span = f"{_fmt(v.low)} to {_fmt(v.high)}" if v.low is not None or v.high is not None else ""
        span = span.replace(" to ", " to ") if span != " to " else ""
        out.append(f"| `{v.path}` | {v.value:g} | {v.unit} | {span} | [{v.source}](#{v.source}) |")
    out += ["", "### Sources", ""]
    for key, s in SOURCES.items():
        links = ", ".join(f"<{u}>" for u in s.urls)
        note = f" Estimate: {s.note}" if s.note else ""
        out.append(f'- <a id="{key}"></a>**{key}** ({s.kind}): {s.title}.{note}' + (f" {links}" if links else ""))
    out += ["", "### Numbers that are not physical values", ""]
    out += [f"- `{name}`: {why}." for name, why in NOT_PHYSICAL.items()]
    return "\n".join(out) + "\n"


if __name__ == "__main__":
    print(table())
