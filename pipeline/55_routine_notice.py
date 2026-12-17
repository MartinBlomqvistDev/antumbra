"""Read the notice status of routine cattle inspections per county, as delivered.

Step 55 of the pipeline, run after step 54. Tillämpningsnot 11 in
docs/BEGARANMALL.md pre-registered this before the request went out on
26 November 2026: the same reports as the 336 of 21 August, for cattle in 2024
and 2025, with the control type group set to routine inspections. The Board of
Agriculture delivered 84 reports on 8 December 2026.

**The group is called Normalkontroll, and its type names differ from the
spreadsheet's.** Every report names the group Normalkontroll and lists seven
control types: Normal kontroll riktad, risk and slump, Fullständig tv-kontroll,
and three kinds of Utökad tv-kontroll. The row level spreadsheet, and the
Board's own list of routine types in its e-mail of 14 August, say Rutinkontroll
risk and slump, Fullständig gv-kontroll, Normal kontroll riktad and Ansökan
tillstånd. The pairs read as the same types under older and newer names, but
the Board has not said so. The step therefore checks the counts as well: the
reports' total per county and year against the spreadsheet's routine rows,
which run five to six per cent higher because of duplicated keepers.

**The pre-registered test is the range.** Each county's exact unannounced
share among routine inspections must fall inside the range step 54 computed
from the two margins. A share outside it means that the duplicate assumption,
or the reading of the group as routine, does not hold for that county, and the
row says so instead of being dropped.

**The point tables are not read here.** The new reports also carry answers per
control point, yes and no, for announced and unannounced inspections apart.
They tie no answer to an inspection, so they cannot give the deficiency share
that section 10's within-county comparison needs. They are left unread here.
Step 56 reads them for the replacement measure of tillämpningsnot 12, the share
of No answers among assessed checkpoints. The note was written before the
answers were read, except in Stockholm's two tables for announced inspections,
which it declares.

Writes data/rutin_oanmalda.jsonl, one row per county and year.

Usage:
    python pipeline/55_routine_notice.py
"""

from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path
from typing import Any

import openpyxl

ROOT = Path(__file__).resolve().parent.parent
REPORTS = ROOT / "data" / "leveranser" / "jordbruksverket_C_rutin" / "rapporter"
MIX = ROOT / "data" / "kontrollmix.jsonl"
OUT = ROOT / "data" / "rutin_oanmalda.jsonl"

GROUP = "Normalkontroll"
TYPES = (
    "Normal kontroll, riktad",
    "Normal kontroll, risk",
    "Normal kontroll, slump",
    "Fullständig tv-kontroll",
    "Utökad tv-kontroll animalieproduktionens djur",
    "Utökad tv-kontroll gris",
    "Utökad tv-kontroll kalv",
)
FIELDS = (
    "Checklista",
    "Länsbokstav",
    "Kontrolltypgrupp",
    "Aviserad",
    "Kontrolldatum fr.o.m",
    "Kontrolldatum t.o.m",
    "Antal gånger checklista använd",
)


# Step 54 writes the bounds rounded to four decimals, so a share on the bound
# can sit up to half a unit in the fourth decimal outside it. No county lies
# that close today; the tolerance keeps a future one from flipping on rounding.
ROUNDING = 5e-5


def load_step(number: str, name: str) -> Any:
    """Import an earlier step for its constants, the way step 41 does."""
    path = next((ROOT / "pipeline").glob(f"{number}_*.py"))
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:  # pragma: no cover - import guard
        raise SystemExit(f"kan inte importera {path}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def read_report(path: Path) -> dict:
    """The parameters and the count one report carries, and nothing else."""
    sheet = openpyxl.load_workbook(path, data_only=True, read_only=True).worksheets[0]
    fields: dict[str, Any] = {}
    types: list[str] = []
    for row in sheet.iter_rows(values_only=True):
        values = [cell for cell in row if cell is not None]
        if len(values) < 2 or not isinstance(values[0], str):
            continue
        key = values[0].strip()
        if key == "Kontrolltyp":
            types.append(values[1])
        elif key in FIELDS:
            fields[key] = values[1]
    missing = [key for key in FIELDS if key not in fields]
    if missing:
        raise SystemExit(f"{path.name}: saknar {missing}")
    if fields["Kontrolltypgrupp"] != GROUP or tuple(types) != TYPES:
        raise SystemExit(f"{path.name}: annan grupp eller andra kontrolltyper")
    if fields["Checklista"] != "Nötkreatur":
        raise SystemExit(f"{path.name}: checklistan är {fields['Checklista']}")
    start, end = fields["Kontrolldatum fr.o.m"], fields["Kontrolldatum t.o.m"]
    if (start.month, start.day, end.month, end.day) != (1, 1, 12, 31):
        raise SystemExit(f"{path.name}: perioden är inte ett helt år")
    if start.year != end.year:
        raise SystemExit(f"{path.name}: perioden spänner över två år")
    announced = fields["Aviserad"]
    if announced not in ("JA", "NEJ"):
        raise SystemExit(f"{path.name}: Aviserad är {announced!r}")
    if (announced == "JA") != (" anmälda " in f" {path.name} "):
        raise SystemExit(f"{path.name}: filnamnet och fältet Aviserad säger olika")
    return {
        "lansbokstav": fields["Länsbokstav"],
        "ar": start.year,
        "aviserad": announced == "JA",
        "anvandningar": int(fields["Antal gånger checklista använd"]),
        "fil": path.name,
    }


def main() -> int:
    """Read the 84 reports, test them against the ranges, and write the rows."""
    letters = load_step("27", "announced").COUNTY
    counties = load_step("28", "unannounced").COUNTY
    reports = [read_report(path) for path in sorted(REPORTS.glob("*.xlsx"))]
    if len(reports) != 84:
        raise SystemExit(f"{len(reports)} rapporter, väntade 84")
    cells: dict[tuple[str, int], dict[bool, dict]] = {}
    for report in reports:
        key = (counties[letters[report["lansbokstav"]]], report["ar"])
        slot = cells.setdefault(key, {})
        if report["aviserad"] in slot:
            raise SystemExit(f"två rapporter för samma cell: {key}")
        slot[report["aviserad"]] = report
    ranges = {
        (row["myndighet"], row["ar"]): row
        for row in (json.loads(line) for line in MIX.read_text("utf-8").splitlines())
    }
    rows = []
    for key in sorted(cells):
        slot = cells[key]
        if set(slot) != {True, False}:
            raise SystemExit(f"cellen {key} saknar aviserad eller oaviserad")
        announced, unannounced = slot[True]["anvandningar"], slot[False]["anvandningar"]
        total = announced + unannounced
        share = unannounced / total if total else None
        bound = ranges[key]
        inside = (
            share is not None
            and bound["oanmalda_bland_rutin_min"] - ROUNDING
            <= share
            <= bound["oanmalda_bland_rutin_max"] + ROUNDING
        )
        rows.append(
            {
                "myndighet": key[0],
                "ar": key[1],
                "kontrolltypgrupp": GROUP,
                "aviserade": announced,
                "oaviserade": unannounced,
                "andel_oanmalda": round(share, 4) if share is not None else None,
                "spann_min": bound["oanmalda_bland_rutin_min"],
                "spann_max": bound["oanmalda_bland_rutin_max"],
                "inom_spannet": inside,
                "rutin_rader_excel": bound["rutin_rader"],
                "kvot_mot_excel": round(total / bound["rutin_rader"], 4)
                if bound["rutin_rader"]
                else None,
                "filer": [slot[True]["fil"], slot[False]["fil"]],
            }
        )
    with OUT.open("w", encoding="utf-8", newline="\n") as out:
        for row in rows:
            out.write(json.dumps(row, ensure_ascii=False) + "\n")
    print(f"{len(rows)} rader -> {OUT.name}")
    for year in sorted({row["ar"] for row in rows}):
        own = [row for row in rows if row["ar"] == year]
        unannounced = sum(row["oaviserade"] for row in own)
        total = sum(row["aviserade"] + row["oaviserade"] for row in own)
        inside = sum(row["inom_spannet"] for row in own)
        print(
            f"{year}: {unannounced} av {total} rutinkontroller oanmälda "
            f"({unannounced / total:.4f}); inom spannet {inside} av {len(own)}"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
