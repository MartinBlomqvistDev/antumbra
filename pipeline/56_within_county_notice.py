"""Compare unannounced and announced routine inspections within each county.

Step 56 of the pipeline, run after step 55. Section 10 of docs/BEGARANMALL.md
pre-registered the hypothesis in August 2026: unannounced inspections find
deficiencies more often than announced ones. One of its two tests compares the
two within the same county. The August extract never crossed notice status with
findings, so that test stayed untried. The 84 routine reports delivered on
8 December 2026 carry both, one point table per county, year and notice status.
Tillämpningsnot 12 in the same file pre-registered every definition below
before the answers were read, apart from the two tables the note names.

**The measure stands in for section 10's, and the note says so.** Section 10
counts inspections with at least one deficiency. A report sums the answers per
control point over every inspection in its cell and never ties an answer to an
inspection, so that share cannot be computed. The measure here is the share of
Nej among the points that were assessed, Ja or Nej, over the 58 points of the
cattle checklist. Every one of them is worded so that Nej is the deficient
answer.

**The county is the unit.** Every county and year with at least three
inspections on both sides contributes the difference unannounced minus
announced, weighted by n_a n_u / (n_a + n_u). Under the null, notice status
carries no information within a county, so the test flips the sign of each
county's contribution, both years together, over all 2^K patterns. Nothing is
sampled, and no seed enters the primary test. The seed below drives only the
calibration, which reads nothing but the published counts.

**The step does not open a report before the note is public.** It fetches
origin, and it refuses to read a report unless the commit that added the note
is on origin/main and this file is identical to the copy there.

Usage:
    python pipeline/56_within_county_notice.py --calibrate  # published counts only
    python pipeline/56_within_county_notice.py --layout     # text cells only
    python pipeline/56_within_county_notice.py              # the analysis, run once

The analysis writes data/rutin_punktsvar.jsonl, data/rutin_jamforelse.jsonl and
data/rutin_jamforelse_utfall.jsonl.
"""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import subprocess
import sys
from collections import defaultdict
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import numpy as np
import openpyxl

ROOT = Path(__file__).resolve().parent.parent
REPORTS = ROOT / "data" / "leveranser" / "jordbruksverket_C_rutin" / "rapporter"
MANIFEST = ROOT / "data" / "leveranser_manifest.jsonl"
ROUTINE = ROOT / "data" / "rutin_oanmalda.jsonl"
ANSWERS = ROOT / "data" / "rutin_punktsvar.jsonl"
CONTRASTS = ROOT / "data" / "rutin_jamforelse.jsonl"
OUTCOME = ROOT / "data" / "rutin_jamforelse_utfall.jsonl"
NOTE = "docs/BEGARANMALL.md"
HEADING = "### Tillämpningsnot 12,"
SELF = "pipeline/56_within_county_notice.py"

FLOOR = 3  # inspections on each side, for inclusion and for publication
ALPHA = 0.05
MIN_COUNTIES = 10  # fewer left after the gates, and the comparison is not testable
UNSPLIT = 1.5  # answers per point and inspection that betray an unsplit table
EXPOSED = ("Stockholms län",)  # its two announced tables were printed on 10 December
# Tillämpningsnot 12, point 4: county-years, counties, unannounced and announced
# inspections, and the sum of the weights. Any other selection stops the step
# before a report is opened.
REGISTERED = (28, 17, 370, 2436, 302.05)
PINNED = (  # what the selection and the descriptives rest on, held to origin/main
    "pipeline/28_unannounced_hypothesis.py",
    "data/foranmalda.jsonl",
    "data/rutin_oanmalda.jsonl",
    "data/bristandel.jsonl",
    "data/leveranser_manifest.jsonl",
)
SEED = 20260821  # the calibration only
CALIBRATION_POINTS = 40  # assessed points per inspection, assumed
CALIBRATION_LEVEL = 1.5  # deficient answers per inspection, assumed
SENSITIVITY_FLOORS = (1, 5)
E1_MIN = 20  # step 28's floor, on both sides of the across-county correlation

HEADER = (
    "Kategori",
    "Kontrollpunkt",
    "Beskrivning",
    None,
    "Ja",
    "Nej",
    "Ej aktuell",
    "Ej kontrollerad",
    "Summa per kontrollpunkt",
)
HEADER_ROW = 16
WIDTH = 9
ANSWERED = "Antal svar"
MARK = "<tal>"  # what a masked number shows as
USED = "Antal gånger checklista använd"
POINTS = (
    (
        "Personal",
        "Nöt 1",
        "Personalstyrkan är tillräcklig och den har lämpliga färdigheter och kunskaper"
        " samt yrkesskicklighet.",
    ),
    ("Kontroll", "Nöt 2", "Daglig tillsyn sker normalt av alla djur."),
    ("Kontroll", "Nöt 3", "Kravet på extra tillsyn är uppfyllt."),
    ("Kontroll", "Nöt 5", "Klövarna inspekteras regelbundet och verkas vid behov."),
    ("Kontroll", "Nöt 6", "Nötkreaturens hull är godtagbart."),
    ("Kontroll", "Nöt 7", "Nötkreaturen hålls tillfredställande rena."),
    (
        "Kontroll",
        "Nöt 9",
        "Sjuka/skadade nötkreatur äldre än 6 månader ges nödvändig vård och de som "
        "behöver särskild vård kan tas omhand i särskilt utrymme.",
    ),
    (
        "Kontroll",
        "Nöt 23",
        "Belysning finns så att tillsyn av nötkreatur äldre än 6 månader alltid kan "
        "ske utan svårigheter",
    ),
    ("Kontroll", "Nöt 44", "Kraven på tillsyn av kalvar är uppfyllda."),
    (
        "Kontroll",
        "Nöt 45",
        "Sjuka/skadade kalvar ges nödvändig vård. Kalvar som behöver särskild vård kan"
        " tas omhand i särskilt utrymme.",
    ),
    (
        "Kontroll",
        "Nöt 46",
        "Vid avlivning av djur i besättningen görs detta av en person med tillräckliga"
        " kunskaper och på ett sätt som är i enlighet med regelverket.",
    ),
    (
        "Kontroll",
        "Nöt 58",
        "Djuren hålls på ett sådant sätt att tillsynen över dem kan ske utan "
        "svårigheter.",
    ),
    (
        "Dokumentation",
        "Nöt 10",
        "Det finns journaler över läkemedelsanvändningen för minst 5 år tillbaka samt "
        "antalet dödsfall i besättningen för minst 3 år tillbaka i tiden.",
    ),
    (
        "Rörelsefrihet",
        "Nöt 11",
        "Utrymmen för nötkreatur äldre än 6 månader är enligt gällande "
        "måttföreskrifter.",
    ),
    (
        "Rörelsefrihet",
        "Nöt 13",
        "Kalvar hålls lösgående och på ett sådant sätt att de kan ligga ner, vila, stå"
        " upp och hålla sig själva rena.",
    ),
    (
        "Rörelsefrihet",
        "Nöt 56",
        "Nötkreatur äldre än 6 månader hålls så att deras sociala kontaktbehov är "
        "tillgodosett.",
    ),
    (
        "Rörelsefrihet",
        "Nöt 57",
        "Kravet på rörelsefrihet och hållande i lösdriftssystem är uppfyllt.",
    ),
    (
        "Utrymmeskrav",
        "Nöt 12",
        "Utrymmen för kalvar är enligt gällande måttföreskrifter.",
    ),
    (
        "Utrymmeskrav",
        "Nöt 14",
        "Kraven för hållande av kalvar individuellt och i grupp är uppfyllda.",
    ),
    (
        "Utrymmeskrav",
        "Nöt 15",
        "Kalvgömma finns för kalvar upp till 3 månaders ålder i lösdriftstallar för "
        "amkor eller dikor.",
    ),
    ("Utrymmeskrav", "Nöt 42", "Kraven kring utrymmen för kalvning är uppfyllda."),
    (
        "Byggnader och andra utrymmen",
        "Nöt 8",
        "Förbudet mot utrustning som ger nötkreaturen en elektrisk stöt är uppfyllt.",
    ),
    (
        "Byggnader och andra utrymmen",
        "Nöt 16",
        "Föremål och ämnen som kan skada nötkreaturen förvaras oåtkomliga för djuren.",
    ),
    (
        "Byggnader och andra utrymmen",
        "Nöt 17",
        "För nötkreatur äldre än 6 månader är kraven på inredningens utformning "
        "avseende skaderisker etc. uppfyllt.",
    ),
    (
        "Byggnader och andra utrymmen",
        "Nöt 18",
        "Golv och liggytor har en jämn och halksäker yta.",
    ),
    (
        "Byggnader och andra utrymmen",
        "Nöt 19",
        "Kraven för användning av dränerat golv är uppfyllda.",
    ),
    (
        "Byggnader och andra utrymmen",
        "Nöt 20",
        "Krav kring brandskydd och beredskap vid elavbrott är uppfyllda.",
    ),
    (
        "Byggnader och andra utrymmen",
        "Nöt 21",
        "Stall för nötkreatur äldre än 6 månader har en luftkvalitet och ett "
        "stallklimat som är anpassat till djurslaget och djurhållningsformen.Uppmätta "
        "värden:",
    ),
    (
        "Byggnader och andra utrymmen",
        "Nöt 24",
        "Kraven på dagsljusinsläpp och belysning för nötkreatur äldre än 6 månader är "
        "uppfyllda.",
    ),
    (
        "Byggnader och andra utrymmen",
        "Nöt 25",
        "Buller i stallet har godtagbar nivå och frekvens.Uppmätta värden:",
    ),
    (
        "Byggnader och andra utrymmen",
        "Nöt 31",
        "Stallutrymmen rengörs och utgödslas på ett sätt som ger en god hygien och god"
        " djurhälsa.",
    ),
    (
        "Byggnader och andra utrymmen",
        "Nöt 32",
        "Kraven på ströets kvalitet och användningen av strö på liggytor är uppfyllda.",
    ),
    (
        "Byggnader och andra utrymmen",
        "Nöt 33",
        "Liggytor hålls rena och torra samt är anpassade efter djurslag och "
        "stallklimat",
    ),
    (
        "Byggnader och andra utrymmen",
        "Nöt 34",
        "Kraven på bete för nötkreatur är uppfyllda.",
    ),
    (
        "Byggnader och andra utrymmen",
        "Nöt 35",
        "Kraven på betesmarker, rastgårdar, markytor, drivningsvägar och drivning samt"
        " stängsel är uppfyllda.",
    ),
    (
        "Byggnader och andra utrymmen",
        "Nöt 36",
        "Kraven för hållande av utegångsdjur är uppfyllda.",
    ),
    (
        "Byggnader och andra utrymmen",
        "Nöt 47",
        "För kalvar är kraven på inredningens utformning avseende skaderisker etc. "
        "uppfyllt.",
    ),
    (
        "Byggnader och andra utrymmen",
        "Nöt 48",
        "Stall för kalvar har en luftkvalitet och ett stallklimat som är anpassat till"
        " djurslaget och djurhållningsformen. Uppmätta värden.",
    ),
    (
        "Byggnader och andra utrymmen",
        "Nöt 49",
        "Utfodrings- och vattensystem för kalvar är utformade, konstruerade, placerade"
        " och underhålls så att risken för förorening av foder och vatten minimeras.",
    ),
    (
        "Byggnader och andra utrymmen",
        "Nöt 59",
        "Stallet är förprövat och godkänt vid slutbesiktning.",
    ),
    (
        "Minimikrav på belysning",
        "Nöt 50",
        "Belysning finns så att tillsyn av kalvar alltid kan ske utan svårigheter och "
        "övriga krav på belysning och dagsljusinsläpp är uppfyllda.",
    ),
    (
        "Automatisk eller mekanisk utrustning",
        "Nöt 4",
        "Automatiska system och anordningar hos nötkreatur äldre än 6 månader ges "
        "daglig tillsyn.",
    ),
    (
        "Automatisk eller mekanisk utrustning",
        "Nöt 22",
        "Mekaniskt ventilerade stallar med nötkreatur äldre än 6 månader har "
        "nödventilation",
    ),
    (
        "Automatisk eller mekanisk utrustning",
        "Nöt 51",
        "Automatiska system och anordningar hos kalvar ges daglig tillsyn.",
    ),
    (
        "Automatisk eller mekanisk utrustning",
        "Nöt 52",
        "Mekaniskt ventilerade stallar med kalvar har nödventilation och är utrustade "
        "med en fungerande larmanordning.",
    ),
    (
        "Foder, vatten och andra ämnen",
        "Nöt 26",
        "Utfodrings- och vattensystem är utformade, dimensionerade och placerade så "
        "att de medger ett lugnt och naturligt intag av foder och vatten.",
    ),
    (
        "Foder, vatten och andra ämnen",
        "Nöt 27",
        "Djuren ges foder av god kvalitet som garanterar en tillräcklig, allsidig och "
        "välbalanserad näringstillförsel.",
    ),
    (
        "Foder, vatten och andra ämnen",
        "Nöt 28",
        "Kalvar utfodras minst 2 gånger/dag och kan i tillämpliga fall utfodras "
        "samtidigt",
    ),
    (
        "Foder, vatten och andra ämnen",
        "Nöt 30",
        "För nötkreatur äldre än 6 månader är kraven på tillgång till vatten och "
        "vattnets kvalitet uppfyllda.",
    ),
    (
        "Foder, vatten och andra ämnen",
        "Nöt 40",
        "Hormoner och andra ämnen används endast på tillåtet sätt",
    ),
    ("Foder, vatten och andra ämnen", "Nöt 43", "Nyfödda kalvar får råmjölk"),
    (
        "Foder, vatten och andra ämnen",
        "Nöt 53",
        "Kraven på kalvars tillgång till vatten och vattnets kvalitet är uppfyllda.",
    ),
    ("Hemoglobinhalt", "Nöt 54", "Kalvar ges foder med tillräckligt järninnehåll."),
    (
        "Fiberhaltigt foder",
        "Nöt 29",
        "Kalvar har senast från 2 veckors ålder fri tillgång till grovfoder",
    ),
    ("Stympning", "Nöt 37", "Kraven kring avhorning är uppfyllda."),
    (
        "Stympning",
        "Nöt 38",
        "Övriga operativa ingrepp utförs på ett djurskyddsmässigt acceptabelt sätt.",
    ),
    ("Stympning", "Nöt 39", "Kraven som gäller för injektioner är uppfyllda."),
    (
        "Avelsförfarande",
        "Nöt 41",
        "Kravet på att avel inte innebär kalvningssvårigheter eller annat lidande är "
        "uppfyllt.",
    ),
)
OTHER = (
    "Övrigt",
    "Nöt 55",
    "Stämmer det att inga övriga brister upptäcktes vid kontrollen?",
)


def load_step(number: str, name: str) -> Any:
    """Import an earlier step for its functions, the way step 55 does."""
    path = next((ROOT / "pipeline").glob(f"{number}_*.py"))
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:  # pragma: no cover - import guard
        raise SystemExit(f"kan inte importera {path}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def clean(value: Any) -> Any:
    """Collapse whitespace in a text cell; the reports pad some with no-break spaces."""
    return " ".join(value.split()) if isinstance(value, str) else value


# --- the selection, from published counts only -------------------------------


@dataclass(frozen=True)
class CountyYear:
    """One county and year: the published counts and the two report files."""

    county: str
    year: int
    announced: int
    unannounced: int
    files: tuple[str, str]  # announced, unannounced

    @property
    def weight(self) -> float:
        """n_a n_u / (n_a + n_u): the precision of a difference between the arms."""
        total = self.announced + self.unannounced
        return self.announced * self.unannounced / total if total else 0.0


def load_cells() -> list[CountyYear]:
    """The 42 county-years as step 55 published them, in file order."""
    rows = [
        json.loads(line) for line in ROUTINE.read_text("utf-8").splitlines() if line
    ]
    return [
        CountyYear(
            row["myndighet"],
            row["ar"],
            row["aviserade"],
            row["oaviserade"],
            (row["filer"][0], row["filer"][1]),
        )
        for row in rows
    ]


def all_types() -> dict[tuple[str, int], tuple[int, int]]:
    """Cattle inspections over every control type group, from the August reports."""
    found = load_step("28", "unannounced").load_announced()
    return {
        (county, year): counts
        for (county, species, year), counts in found.items()
        if species == "nötkreatur"
    }


def exclusion(
    cell: CountyYear,
    totals: dict[tuple[str, int], tuple[int, int]],
    floor: int = FLOOR,
    exposed: tuple[str, ...] = EXPOSED,
) -> str | None:
    """Why a county-year is left out before any answer is read, or None."""
    if min(cell.announced, cell.unannounced) < floor:
        return f"färre än {floor} kontroller på ena sidan"
    announced, unannounced = totals[(cell.county, cell.year)]
    if cell.announced > announced or cell.unannounced > unannounced:
        return "fler rutinkontroller än kontroller över alla kontrolltypgrupper"
    if cell.county in exposed:
        return "punkttabellerna för aviserade kontroller sedda före förregistreringen"
    return None


# --- the randomisation test ---------------------------------------------------


def sign_patterns(k: int) -> np.ndarray:
    """Every assignment of +1 or -1 to k counties, one row each, all +1 first."""
    bits = (np.arange(2**k, dtype=np.int64)[:, None] >> np.arange(k)) & 1
    return np.where(bits == 1, -1.0, 1.0)


def critical_value(values: np.ndarray, alpha: float = ALPHA) -> float | None:
    """The smallest value that alpha or less of the patterns reach or exceed."""
    ordered = np.sort(values)
    at_or_above = len(ordered) - np.searchsorted(ordered, ordered, side="left")
    allowed = ordered[at_or_above <= alpha * len(ordered)]
    return float(allowed.min()) if allowed.size else None


def randomisation_test(contributions: dict[str, float], total_weight: float) -> dict:
    """T, its exact one-sided p over every sign pattern, and what support needed."""
    counties = sorted(contributions)
    d = np.array([contributions[name] for name in counties], dtype=float)
    values = np.round(sign_patterns(len(d)) @ d / total_weight, 12)
    observed = values[0]
    hits = int(np.count_nonzero(values >= observed - 1e-12))
    return {
        "lan": len(d),
        "monster": len(values),
        "monster_som_nar": hits,
        "T": float(observed),
        "p": hits / len(values),
        "q95": critical_value(values),
        "lan_med_positiv_skillnad": int(np.count_nonzero(d > 0)),
    }


def contributions(rows: list[dict], key: str) -> tuple[dict[str, float], float]:
    """Each county's weighted sum of a contrast, and the weight behind them."""
    found: dict[str, float] = defaultdict(float)
    total = 0.0
    for row in rows:
        if row.get(key) is None:
            continue
        found[row["myndighet"]] += row["vikt"] * row[key]
        total += row["vikt"]
    return dict(found), total


def permutation_outcome(rows: list[dict], key: str) -> dict | None:
    """The randomisation test over the rows that carry the contrast."""
    found, total = contributions(rows, key)
    return randomisation_test(found, total) if found and total else None


# --- reading a report ---------------------------------------------------------


@dataclass
class Table:
    """One report's point table, with whatever kept it from being read cleanly."""

    file: str
    used: int | None = None
    points: dict[str, tuple[int, int, int, int, int]] = field(default_factory=dict)
    answered: tuple[Any, ...] = ()
    other: Any = None
    layout: list[str] = field(default_factory=list)  # G1
    unusable: list[str] = field(default_factory=list)  # G2, excluding
    arithmetic: list[str] = field(default_factory=list)  # G2, reported only

    @property
    def usable(self) -> bool:
        """Whether the table can enter any measure."""
        return not self.layout and not self.unusable


def sheet_rows(path: Path) -> list[tuple[Any, ...]]:
    """Every row of the first sheet, padded to a common width."""
    sheet = openpyxl.load_workbook(path, data_only=True, read_only=True).worksheets[0]
    rows = [tuple(row) for row in sheet.iter_rows(values_only=True)]
    width = max([WIDTH, *(len(row) for row in rows)])
    return [row + (None,) * (width - len(row)) for row in rows]


def mask(rows: list[tuple[Any, ...]]) -> list[tuple[Any, ...]]:
    """Keep text and empty cells and hide every other value behind a marker."""
    return [
        tuple(cell if cell is None or isinstance(cell, str) else MARK for cell in row)
        for row in rows
    ]


def numeric_or_empty(cells: tuple[Any, ...]) -> bool:
    """Whether masked cells hold only numbers or nothing."""
    return all(cell is None or cell == MARK for cell in cells)


def empty(cells: tuple[Any, ...]) -> bool:
    """Whether cells hold nothing at all."""
    return all(cell is None for cell in cells)


def layout_problems(rows: list[tuple[Any, ...]]) -> list[str]:
    """Compare rows 16 to 77 and what lies around them with the registered layout.

    Works on masked rows, so that no answer is looked at: a number shows only as
    the marker, and the check asks where numbers sit, never what they are.
    """
    last = HEADER_ROW + len(POINTS) + 3
    if len(rows) < last:
        return [f"{len(rows)} rader, väntade minst {last}"]
    problems: list[str] = []
    for number, row in enumerate(rows[: HEADER_ROW - 1], start=1):
        if not empty(row[2:]):
            problems.append(f"rad {number}: något utanför de två första kolumnerna")
    if tuple(clean(cell) for cell in rows[HEADER_ROW - 1][:WIDTH]) != HEADER:
        problems.append(f"rad {HEADER_ROW}: rubrikraden avviker")
    for offset, point in enumerate(POINTS, start=1):
        row = rows[HEADER_ROW - 1 + offset]
        if tuple(clean(cell) for cell in row[:3]) != point:
            problems.append(f"rad {HEADER_ROW + offset}: väntade {point[1]}")
        if row[3] is not None or not numeric_or_empty(row[4:WIDTH]):
            problems.append(
                f"rad {HEADER_ROW + offset}: annat än tal i svarskolumnerna"
            )
    other = rows[last - 3]
    if tuple(clean(cell) for cell in other[:3]) != OTHER:
        problems.append(f"rad {last - 2}: väntade Övrigt")
    if not numeric_or_empty(other[3:4]) or not empty(other[4:WIDTH]):
        problems.append(f"rad {last - 2}: Övrigt har en annan form")
    answered = rows[last - 2]
    if clean(answered[0]) != ANSWERED or not empty(answered[1:4]):
        problems.append(f"rad {last - 1}: väntade {ANSWERED}")
    if not numeric_or_empty(answered[4:WIDTH]):
        problems.append(f"rad {last - 1}: annat än tal i summorna")
    used = rows[last - 1]
    if clean(used[0]) != USED or not empty(used[1:3]) or not empty(used[4:WIDTH]):
        problems.append(f"rad {last}: väntade {USED}")
    if not numeric_or_empty(used[3:4]):
        problems.append(f"rad {last}: antalet kontroller är inte ett tal")
    for number, row in enumerate(rows, start=1):
        if not empty(row[WIDTH:]):
            problems.append(f"rad {number}: något utanför kolumn {WIDTH}")
        if number > last and not empty(row):
            problems.append(f"rad {number}: något efter tabellen")
    return problems


def count(value: Any) -> int | None:
    """A whole, non-negative count, with an empty cell as zero, or None."""
    if value is None:
        return 0
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    if value < 0 or value != int(value):
        return None
    return int(value)


def read_table(path: Path) -> Table:
    """The layout check first; the answers only if the layout holds."""
    rows = sheet_rows(path)
    table = Table(file=path.name, layout=layout_problems(mask(rows)))
    if table.layout:
        return table
    sums = [0, 0, 0, 0, 0]
    for offset, (_, code, _) in enumerate(POINTS, start=1):
        row = rows[HEADER_ROW - 1 + offset]
        values = [count(cell) for cell in row[4:WIDTH]]
        if any(value is None for value in values):
            table.unusable.append(f"{code}: ett värde är inte ett heltal från noll")
            continue
        ja, nej, not_applicable, not_checked, total = values
        if ja + nej + not_applicable + not_checked != total:
            table.arithmetic.append(f"{code}: summan stämmer inte")
        table.points[code] = (ja, nej, not_applicable, not_checked, total)
        sums = [left + right for left, right in zip(sums, values, strict=True)]
    table.other = rows[HEADER_ROW + len(POINTS)][3]
    table.answered = tuple(rows[HEADER_ROW + len(POINTS) + 1][4:WIDTH])
    if not table.unusable and tuple(count(cell) for cell in table.answered) != tuple(
        sums
    ):
        table.arithmetic.append(f"{ANSWERED} stämmer inte med kolumnsummorna")
    table.used = count(rows[HEADER_ROW + len(POINTS) + 2][3])
    return table


def signature(table: Table) -> tuple:
    """The numeric content of rows 17 to 76, for finding tables that repeat."""
    return (tuple(table.points.get(code) for _, code, _ in POINTS), table.answered)


def sha256(path: Path) -> str:
    """The file's digest, read in blocks."""
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def hash_problems(names: list[str]) -> list[str]:
    """G0: every report must still be the file that was archived."""
    recorded = {}
    for line in MANIFEST.read_text("utf-8").splitlines():
        row = json.loads(line)
        recorded[row["path"]] = row["sha256"]
    problems = []
    for name in names:
        key = f"jordbruksverket_C_rutin/rapporter/{name}"
        if recorded.get(key) != sha256(REPORTS / name):
            problems.append(f"{name}: sha256 stämmer inte med leveransmanifestet")
    return problems


def provenance() -> tuple[str, str, bool]:
    """The note's commit, HEAD, and whether the step is still as the note left it.

    Refuses while the note is not on origin/main, when the note's commit does not
    hold the step, and when the step or an input it rests on differs from
    origin/main. An untracked copy of the step counts as different.
    """

    def git(*args: str) -> subprocess.CompletedProcess:
        return subprocess.run(
            ["git", *args], cwd=ROOT, capture_output=True, text=True, encoding="utf-8"
        )

    if git("fetch", "origin").returncode:
        raise SystemExit("git fetch misslyckades; steget öppnar ingen rapport")
    found = git("log", "--format=%H", "-S", HEADING, "--", NOTE).stdout.split()
    if not found:
        raise SystemExit("tillämpningsnot 12 finns inte i historiken")
    note = found[-1]
    if git("merge-base", "--is-ancestor", note, "origin/main").returncode:
        raise SystemExit("tillämpningsnot 12 ligger inte på origin/main")
    if git("cat-file", "-e", f"{note}:{SELF}").returncode:
        raise SystemExit("steget committades inte med tillämpningsnot 12")
    remote = git("rev-parse", "--verify", "--quiet", f"origin/main:{SELF}").stdout
    if not remote.strip() or remote.strip() != git("hash-object", SELF).stdout.strip():
        raise SystemExit("steget finns inte på origin/main eller skiljer sig därifrån")
    if git("diff", "--quiet", "origin/main", "--", *PINNED).returncode:
        raise SystemExit("ett av stegets underlag skiljer sig från origin/main")
    as_noted = not git("diff", "--quiet", note, "origin/main", "--", SELF).returncode
    return note, git("rev-parse", "HEAD").stdout.strip(), as_noted


def registered_selection(
    cells: list[CountyYear], totals: dict[tuple[str, int], tuple[int, int]]
) -> None:
    """Stop unless the published counts give the selection the note registers."""
    kept = [cell for cell in cells if exclusion(cell, totals) is None]
    found = (
        len(kept),
        len({cell.county for cell in kept}),
        sum(cell.unannounced for cell in kept),
        sum(cell.announced for cell in kept),
        round(sum(cell.weight for cell in kept), 2),
    )
    if found != REGISTERED:
        raise SystemExit(f"urvalet avviker från tillämpningsnot 12: {found}")


def unsaved_outputs() -> list[str]:
    """An earlier run's output files that are not committed yet."""
    paths = [
        path.relative_to(ROOT).as_posix() for path in (ANSWERS, CONTRASTS, OUTCOME)
    ]
    status = subprocess.run(
        ["git", "status", "--porcelain", "--", *paths],
        cwd=ROOT,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    return status.stdout.splitlines()


# --- the measures --------------------------------------------------------------


def arm(table: Table, used: int) -> dict:
    """What one report says, per inspection and as the share of Nej."""
    ja = sum(values[0] for values in table.points.values())
    nej = sum(values[1] for values in table.points.values())
    not_applicable = sum(values[2] for values in table.points.values())
    not_checked = sum(values[3] for values in table.points.values())
    answers = sum(values[4] for values in table.points.values())
    assessed = ja + nej
    return {
        "andel_nej": nej / assessed if assessed else None,
        "nej_per_kontroll": nej / used,
        "bedomda_per_kontroll": assessed / used,
        "ej_aktuell_per_kontroll": not_applicable / used,
        "ej_kontrollerad_per_kontroll": not_checked / used,
        "svar_per_punkt_och_kontroll": answers / (len(POINTS) * used),
        "ovrigt": table.other,
        "_ja": ja,
        "_nej": nej,
    }


def point_by_point(announced: Table, unannounced: Table) -> float | None:
    """S2: the weighted contrast over points assessed on both sides, or None."""
    top = bottom = 0.0
    for _, code, _ in POINTS:
        ja_a, nej_a = announced.points[code][:2]
        ja_u, nej_u = unannounced.points[code][:2]
        size_a, size_u = ja_a + nej_a, ja_u + nej_u
        if not size_a or not size_u:
            continue
        weight = size_a * size_u / (size_a + size_u)
        top += weight * (nej_u / size_u - nej_a / size_a)
        bottom += weight
    return top / bottom if bottom else None


def contrast(cell: CountyYear, announced: Table, unannounced: Table) -> dict:
    """The three contrasts for one county-year: d, d1 and d2."""
    a, u = arm(announced, cell.announced), arm(unannounced, cell.unannounced)
    d = None
    if a["andel_nej"] is not None and u["andel_nej"] is not None:
        d = u["andel_nej"] - a["andel_nej"]
    return {
        "d": d,
        "d1": u["nej_per_kontroll"] - a["nej_per_kontroll"],
        "d2": point_by_point(announced, unannounced),
    }


def bounds(tables: list[tuple[Table, int]]) -> dict:
    """D3: what the answers allow for the share of inspections with a deficiency."""
    used = sum(n for _, n in tables)
    upper = sum(min(n, sum(v[1] for v in t.points.values())) for t, n in tables)
    valid = [(t, n) for t, n in tables if all(v[4] <= n for v in t.points.values())]
    lower = sum(max(v[1] for v in t.points.values()) for t, n in valid)
    valid_used = sum(n for _, n in valid)
    return {
        "ovre": upper / used if used else None,
        "nedre": lower / valid_used if valid_used else None,
        "celler_med_nedre_grans": len(valid),
        "celler": len(tables),
    }


# --- the calibration, from published counts only ------------------------------


def calibrate() -> list[dict]:
    """How often the test rejects under assumed answer counts, per scenario.

    Nej per inspection is negative binomial with mean lambda, or lambda (1 +
    delta) on the unannounced side, and dispersion k, over an assumed number of
    assessed points. lambda varies between county-years around an assumed level.
    The last scenario gives every county a notice effect that averages to none.
    """
    cells, totals = load_cells(), all_types()
    kept = [cell for cell in cells if exclusion(cell, totals) is None]
    counties = sorted({cell.county for cell in kept})
    index = {name: i for i, name in enumerate(counties)}
    patterns = sign_patterns(len(counties))
    total_weight = sum(cell.weight for cell in kept)
    rng = np.random.default_rng(SEED)
    scenarios = [
        (k, delta, 2000 if delta == 0 else 1000, 0.0)
        for k in (0.5, 0.25)
        for delta in (0.0, 0.2, 0.3, 0.5)
    ]
    scenarios.append((0.5, 0.0, 2000, 0.25))
    out = []
    for k, delta, runs, spread in scenarios:
        rejected, critical = 0, []
        for _ in range(runs):
            effects = np.exp(
                spread * rng.standard_normal(len(counties)) - spread**2 / 2
            )
            d = np.zeros(len(counties))
            for cell in kept:
                level = CALIBRATION_LEVEL * np.exp(0.5 * rng.standard_normal() - 0.125)
                shifted = level * (1 + delta) * effects[index[cell.county]]
                nej_a = rng.negative_binomial(k * cell.announced, k / (k + level))
                nej_u = rng.negative_binomial(k * cell.unannounced, k / (k + shifted))
                share_a = nej_a / (CALIBRATION_POINTS * cell.announced)
                share_u = nej_u / (CALIBRATION_POINTS * cell.unannounced)
                d[index[cell.county]] += cell.weight * (share_u - share_a)
            values = np.round(patterns @ d / total_weight, 12)
            p = np.count_nonzero(values >= values[0] - 1e-12) / len(values)
            rejected += p <= ALPHA
            critical.append(critical_value(values))
        out.append(
            {
                "k": k,
                "delta": delta,
                "lanseffekt": spread,
                "korningar": runs,
                "andel_forkastade": rejected / runs,
                "median_q95_procentenheter": round(100 * float(np.median(critical)), 2),
            }
        )
    return out


# --- the run --------------------------------------------------------------------


def identical(tables: dict[str, Table]) -> list[list[str]]:
    """G4: the groups of usable reports whose numeric tables are the same."""
    groups: dict[tuple, list[str]] = defaultdict(list)
    for name, table in tables.items():
        if table.usable:
            groups[signature(table)].append(name)
    return sorted(sorted(group) for group in groups.values() if len(group) > 1)


def below_floor(row: dict) -> bool:
    """Whether a county-year has fewer than FLOOR inspections on a side."""
    return min(row["aviserade"], row["oaviserade"]) < FLOOR


def public_gate(row: dict) -> str | None:
    """The gate a published row names. G2, G5 and G6 describe a small table."""
    if below_floor(row) and row["grind"] and row["grind"][:2] in ("G2", "G5", "G6"):
        return None
    return row["grind"]


def gate(
    cells: list[CountyYear],
    totals: dict[tuple[str, int], tuple[int, int]],
    tables: dict[str, Table],
) -> list[dict]:
    """One row per county-year: counts, exclusion, gate, measures and contrasts."""
    repeated = {name for group in identical(tables) for name in group}
    rows = []
    for cell in cells:
        announced, unannounced = tables[cell.files[0]], tables[cell.files[1]]
        row: dict[str, Any] = {
            "myndighet": cell.county,
            "ar": cell.year,
            "aviserade": cell.announced,
            "oaviserade": cell.unannounced,
            "vikt": cell.weight,
            "skal": exclusion(cell, totals),
            "grind": None,
            "_cell": cell,
        }
        if announced.layout or unannounced.layout:
            row["grind"] = "G1: layouten avviker"
        elif announced.unusable or unannounced.unusable:
            row["grind"] = "G2: ett värde är inte ett heltal från noll"
        elif set(cell.files) & repeated:
            row["grind"] = "G4: punkttabellen är identisk med en annan rapports"
        for side, table, used in (
            ("aviserad", announced, cell.announced),
            ("oaviserad", unannounced, cell.unannounced),
        ):
            if table.usable and used >= FLOOR:
                row[side] = arm(table, used)
        if row["grind"] is None and min(cell.announced, cell.unannounced) > 0:
            a, u = arm(announced, cell.announced), arm(unannounced, cell.unannounced)
            spread = max(
                a["svar_per_punkt_och_kontroll"], u["svar_per_punkt_och_kontroll"]
            )
            if spread > UNSPLIT:
                row["grind"] = "G5: tabellen verkar inte delad på avisering"
            elif not a["_ja"] + a["_nej"] or not u["_ja"] + u["_nej"]:
                row["grind"] = "G6: inga bedömda kontrollpunkter på ena sidan"
            else:
                row.update(contrast(cell, announced, unannounced))
        rows.append(row)
    return rows


def analysis_set(
    rows: list[dict],
    totals: dict[tuple[str, int], tuple[int, int]],
    floor: int = FLOOR,
    exposed: tuple[str, ...] = EXPOSED,
) -> list[dict]:
    """The rows that a floor and an exposure rule keep, after the gates."""
    return [
        row
        for row in rows
        if row["grind"] is None
        and exclusion(row["_cell"], totals, floor, exposed) is None
    ]


def verdict(primary: dict | None) -> str:
    """The label, decided by the primary test alone."""
    if primary is None:
        return "ej prövbar"
    return "stöd" if primary["T"] > 0 and primary["p"] <= ALPHA else "inget stöd"


def hypothesis_tests(
    rows: list[dict], totals: dict[tuple[str, int], tuple[int, int]]
) -> list[dict]:
    """The primary test, then the secondaries and the sensitivity rows."""
    primary_rows = analysis_set(rows, totals)
    counties = sorted({row["myndighet"] for row in primary_rows})
    primary = (
        permutation_outcome(primary_rows, "d")
        if len(counties) >= MIN_COUNTIES
        else None
    )
    head = {
        "analys": "primär",
        **(primary or {}),
        "utfall": verdict(primary),
        "lan_kvar": len(counties),
        "lan_ar": len(primary_rows),
        "oanmalda": sum(row["oaviserade"] for row in primary_rows),
        "foranmalda": sum(row["aviserade"] for row in primary_rows),
    }
    results = [head]
    if primary is None:
        return results
    weight = sum(row["vikt"] for row in primary_rows)
    for side in ("aviserad", "oaviserad"):
        level = sum(row["vikt"] * row[side]["andel_nej"] for row in primary_rows)
        head[f"niva_{side}"] = level / weight
        head[f"niva_{side}_procent"] = round(100 * level / weight, 10)
    head["viktandel_per_lan"] = {
        county: round(
            sum(row["vikt"] for row in primary_rows if row["myndighet"] == county)
            / weight,
            4,
        )
        for county in counties
    }

    def add(name: str, outcome: dict | None, **extra: Any) -> dict | None:
        results.append({"analys": name, **(outcome or {"ej_beraknad": True}), **extra})
        return outcome

    s1 = add("S1 Nej per kontroll", permutation_outcome(primary_rows, "d1"))
    s2 = add(
        "S2 punkt för punkt",
        permutation_outcome(primary_rows, "d2"),
        utan_gemensam_punkt=[
            f"{row['myndighet']} {row['ar']}"
            for row in primary_rows
            if row["d2"] is None
        ],
    )
    years = {
        year: add(
            f"S3 {year}",
            permutation_outcome([r for r in primary_rows if r["ar"] == year], "d"),
        )
        for year in (2024, 2025)
    }
    add(
        "känslighet Stockholm med",
        permutation_outcome(analysis_set(rows, totals, exposed=()), "d"),
    )
    for floor in SENSITIVITY_FLOORS:
        add(
            f"känslighet golv {floor}",
            permutation_outcome(analysis_set(rows, totals, floor), "d"),
        )
    flipped = 0
    for county in counties:
        left = [row for row in primary_rows if row["myndighet"] != county]
        outcome = add(f"utan {county}", permutation_outcome(left, "d"))
        if outcome and (outcome["p"] <= ALPHA) != (primary["p"] <= ALPHA):
            flipped += 1

    sign = np.sign(primary["T"])
    qualifiers = []
    if s1 and np.sign(s1["T"]) != sign:
        qualifiers.append("Q1")
    if s2 and np.sign(s2["T"]) != sign:
        qualifiers.append("Q2")
    if (
        years[2024]
        and years[2025]
        and np.sign(years[2024]["T"]) != np.sign(years[2025]["T"])
    ):
        qualifiers.append("Q3")
    if flipped:
        qualifiers.append(f"Q4 {flipped} av {len(counties)}")
    secondaries = (s1, s2, years[2024], years[2025])
    if head["utfall"] == "inget stöd" and any(
        s and s["p"] <= ALPHA for s in secondaries
    ):
        qualifiers.append("Q5")
    head["tillagg"] = qualifiers
    for entry in results:
        entry["enhet"] = (
            "Nej per kontroll" if entry["analys"].startswith("S1") else "andel"
        )
        if entry["enhet"] == "andel" and entry.get("T") is not None:
            entry["T_procentenheter"] = round(100 * entry["T"], 10)
            if entry.get("q95") is not None:
                entry["q95_procentenheter"] = round(100 * entry["q95"], 10)
    return results


def descriptives(
    rows: list[dict],
    totals: dict[tuple[str, int], tuple[int, int]],
    tables: dict[str, Table],
) -> list[dict]:
    """D1 to D4 over the primary set. Described, never tested."""
    primary_rows = analysis_set(rows, totals)
    weight = sum(row["vikt"] for row in primary_rows)
    results = []
    for side in ("aviserad", "oaviserad"):
        entry: dict[str, Any] = {"analys": f"D1 {side}"}
        for key in (
            "andel_nej",
            "nej_per_kontroll",
            "bedomda_per_kontroll",
            "ej_aktuell_per_kontroll",
            "ej_kontrollerad_per_kontroll",
            "svar_per_punkt_och_kontroll",
        ):
            total = sum(row["vikt"] * row[side][key] for row in primary_rows)
            entry[key] = total / weight if weight else None
        results.append(entry)

    sums: dict[str, dict[str, list[int]]] = defaultdict(
        lambda: defaultdict(lambda: [0, 0])
    )
    for row in primary_rows:
        for side, name in zip(
            ("aviserad", "oaviserad"), row["_cell"].files, strict=True
        ):
            for category, code, _ in POINTS:
                ja, nej = tables[name].points[code][:2]
                sums[category][side][0] += nej
                sums[category][side][1] += ja + nej
    for category, sides in sums.items():
        entry = {"analys": "D2", "kategori": category}
        for side, (nej, assessed) in sides.items():
            entry[f"andel_nej_{side}"] = nej / assessed if assessed else None
            entry[f"bedomda_{side}"] = assessed
        results.append(entry)

    for position, side in enumerate(("aviserad", "oaviserad")):
        pairs = [
            (
                tables[row["_cell"].files[position]],
                row["aviserade"] if position == 0 else row["oaviserade"],
            )
            for row in primary_rows
        ]
        results.append({"analys": f"D3 {side}", **bounds(pairs)})
    deficiency = load_step("28", "unannounced").load_deficiency()
    inside = 0
    for row in primary_rows:
        announced, unannounced = (tables[name] for name in row["_cell"].files)
        joined = Table(
            file="",
            points={
                code: tuple(
                    a + u
                    for a, u in zip(
                        announced.points[code], unannounced.points[code], strict=True
                    )
                )
                for _, code, _ in POINTS
            },
        )
        limits = bounds([(joined, row["aviserade"] + row["oaviserade"])])
        keepers, faulty = deficiency.get(
            (row["myndighet"], "nötkreatur", row["ar"], "rutin"), (0, 0)
        )
        if keepers and limits["nedre"] is not None:
            inside += limits["nedre"] <= faulty / keepers <= limits["ovre"]
    results.append(
        {
            "analys": "D3 mot excelfilen",
            "inom_granserna": inside,
            "lan_ar": len(primary_rows),
        }
    )

    others = [
        (
            row[side]["ovrigt"],
            row["aviserade"] if side == "aviserad" else row["oaviserade"],
        )
        for row in rows
        for side in ("aviserad", "oaviserad")
        if side in row
    ]
    results.append(
        {
            "analys": "D4 Övrigt",
            "etikett": OTHER[2],
            "celler": len(others),
            "lika_med_antalet_kontroller": sum(value == used for value, used in others),
        }
    )
    return results


def exploratory(
    rows: list[dict], totals: dict[tuple[str, int], tuple[int, int]]
) -> list[dict]:
    """E1: step 28's across-county test with the exact routine share. Not blind."""
    step28 = load_step("28", "unannounced")
    deficiency = step28.load_deficiency()
    results = []
    for year in (2024, 2025):
        left, right = [], []
        for row in rows:
            cell = row["_cell"]
            if cell.year != year or exclusion(cell, totals, floor=0, exposed=()):
                continue
            keepers, faulty = deficiency.get(
                (cell.county, "nötkreatur", year, "rutin"), (0, 0)
            )
            if cell.announced + cell.unannounced < E1_MIN or keepers < E1_MIN:
                continue
            left.append(cell.unannounced / (cell.announced + cell.unannounced))
            right.append(faulty / keepers)
        if len(left) < 3:
            results.append(
                {"analys": f"E1 {year}", "lan": len(left), "ej_beraknad": True}
            )
            continue
        rho = step28.spearman(left, right)
        results.append(
            {
                "analys": f"E1 {year}",
                "lan": len(left),
                "rho": round(rho, 4),
                "p": step28.permutation_p(left, right, rho),
                "permutationer": step28.PERMUTATIONS,
                "seed": step28.SEED,
            }
        )
    return results


def run() -> int:
    """Read the 84 reports once, gate them, test, and write the three files."""
    note, head, as_noted = provenance()
    cells, totals = load_cells(), all_types()
    registered_selection(cells, totals)
    if unsaved_outputs():
        raise SystemExit("en tidigare körnings filer är inte committade")
    names = [name for cell in cells for name in cell.files]
    stopped = hash_problems(names)
    if stopped:
        raise SystemExit("G0 stoppar steget:\n" + "\n".join(stopped))
    tables = {name: read_table(REPORTS / name) for name in names}
    published = {}
    for cell in cells:
        published[cell.files[0]], published[cell.files[1]] = (
            cell.announced,
            cell.unannounced,
        )
    mismatched = [
        f"{name}: {table.used} mot {published[name]}"
        for name, table in tables.items()
        if not table.layout and table.used != published[name]
    ]
    if mismatched:
        raise SystemExit("G3 stoppar steget:\n" + "\n".join(mismatched))
    rows = gate(cells, totals, tables)
    results = hypothesis_tests(rows, totals)
    if results[0]["utfall"] != "ej prövbar":
        results += descriptives(rows, totals, tables) + exploratory(rows, totals)
    small = {name for name, used in published.items() if used < FLOOR}
    results.append(
        {
            "analys": "grindar",
            "G1": {n: t.layout for n, t in tables.items() if t.layout},
            "G2": {
                n: t.unusable
                for n, t in tables.items()
                if t.unusable and n not in small
            },
            "aritmetik": {
                n: t.arithmetic
                for n, t in tables.items()
                if t.arithmetic and n not in small
            },
            "identiska": identical(tables),
            "uteslutna": [
                f"{row['myndighet']} {row['ar']}: {public_gate(row)}"
                for row in rows
                if public_gate(row)
            ],
        }
    )
    for entry in results:
        entry.update(
            {
                "not_commit": note,
                "kord_commit": head,
                "steget_som_i_notens_commit": as_noted,
            }
        )
    write(rows, tables, results, cells)
    print(f"utfall: {results[0]['utfall']}")
    for entry in results:
        print(json.dumps(entry, ensure_ascii=False))
    return 0


def write(
    rows: list[dict],
    tables: dict[str, Table],
    results: list[dict],
    cells: list[CountyYear],
) -> None:
    """The three files: answers per point, contrasts per county-year, outcomes."""
    with ANSWERS.open("w", encoding="utf-8", newline="\n") as out:
        for cell in cells:
            for announced, name, used in (
                (True, cell.files[0], cell.announced),
                (False, cell.files[1], cell.unannounced),
            ):
                table = tables[name]
                if not table.usable or used < FLOOR:
                    continue
                for category, code, _ in POINTS:
                    ja, nej, not_applicable, not_checked, total = table.points[code]
                    entry = {
                        "myndighet": cell.county,
                        "ar": cell.year,
                        "aviserad": announced,
                        "kod": code,
                        "kategori": category,
                        "ja": ja,
                        "nej": nej,
                        "ej_aktuell": not_applicable,
                        "ej_kontrollerad": not_checked,
                        "summa": total,
                    }
                    out.write(json.dumps(entry, ensure_ascii=False) + "\n")
    with CONTRASTS.open("w", encoding="utf-8", newline="\n") as out:
        for row in rows:
            public = {
                key: value for key, value in row.items() if not key.startswith("_")
            }
            if below_floor(row):
                for key in ("d", "d1", "d2"):
                    public.pop(key, None)
                public["grind"] = public_gate(row)
            for side in ("aviserad", "oaviserad"):
                if side in public:
                    public[side] = {
                        key: value
                        for key, value in public[side].items()
                        if not key.startswith("_")
                    }
            out.write(json.dumps(public, ensure_ascii=False) + "\n")
    with OUTCOME.open("w", encoding="utf-8", newline="\n") as out:
        for entry in results:
            out.write(json.dumps(entry, ensure_ascii=False) + "\n")


def layout() -> int:
    """G0 and G1 over all 84 reports, reading text cells only."""
    provenance()
    cells = load_cells()
    registered_selection(cells, all_types())
    names = [name for cell in cells for name in cell.files]
    problems = hash_problems(names)
    for name in names:
        for problem in layout_problems(mask(sheet_rows(REPORTS / name))):
            problems.append(f"{name}: {problem}")
    print(f"{len(names)} rapporter, {len(problems)} avvikelser")
    for problem in problems:
        print(problem)
    return 1 if problems else 0


def main() -> int:
    """Pick the mode from the command line."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--calibrate", action="store_true", help="published counts only")
    mode.add_argument("--layout", action="store_true", help="text cells only")
    args = parser.parse_args()
    if args.calibrate:
        for row in calibrate():
            print(json.dumps(row, ensure_ascii=False))
        return 0
    if args.layout:
        return layout()
    return run()


if __name__ == "__main__":
    raise SystemExit(main())
