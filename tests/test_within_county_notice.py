"""Unit tests for step 56, the comparison of notice status within each county.

Synthetic workbooks only. The real reports are not in git, and the step may not
read them before tillämpningsnot 12 is public.
"""

import datetime
import hashlib
import importlib.util
import json
import subprocess
import sys
from pathlib import Path

import openpyxl
import pytest

ROOT = Path(__file__).resolve().parent.parent


def load_module():
    """Import the numbered pipeline step, whose name is not an identifier.

    The module is registered before it runs, because its dataclasses look
    themselves up there.
    """
    path = ROOT / "pipeline" / "56_within_county_notice.py"
    spec = importlib.util.spec_from_file_location("within_county_notice", path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


step = load_module()
TYPES = step.load_step("55", "routine_notice").TYPES


def write_report(path, answers, used, announced=True, year=2024):
    """A workbook in the registered layout.

    One (Ja, Nej, Ej aktuell, Ej kontrollerad) per point.
    """
    book = openpyxl.Workbook()
    sheet = book.active
    sheet.append(["Checklista", "Nötkreatur"])
    sheet.append(["Länsbokstav", "Z"])
    sheet.append(["Kontrolltypgrupp", "Normalkontroll"])
    for kind in TYPES:
        sheet.append(["Kontrolltyp", kind])
    sheet.append([])
    sheet.append(["Kontrolldatum fr.o.m", datetime.datetime(year, 1, 1)])
    sheet.append(["Kontrolldatum t.o.m", datetime.datetime(year, 12, 31)])
    sheet.append(["Aviserad", "JA" if announced else "NEJ"])
    sheet.append([])
    sheet.append(list(step.HEADER))
    for point, values in zip(step.POINTS, answers, strict=True):
        sheet.append([*point, None, *values, sum(values)])
    sheet.append([*step.OTHER, used])
    totals = [sum(values[i] for values in answers) for i in range(4)]
    sheet.append([step.ANSWERED, None, None, None, *totals, sum(totals)])
    sheet.append([step.USED, None, None, used])
    book.save(path)
    return path


def uniform(ja, nej, not_applicable=1, not_checked=0):
    return [(ja, nej, not_applicable, not_checked)] * len(step.POINTS)


def edit(path, row, column, value):
    book = openpyxl.load_workbook(path)
    book.active.cell(row=row, column=column, value=value)
    book.save(path)


def test_a_report_reads_back_as_written(tmp_path):
    table = step.read_table(write_report(tmp_path / "a.xlsx", uniform(8, 1), 10))
    assert table.usable
    assert table.used == 10
    assert table.other == 10
    assert table.points["Nöt 1"] == (8, 1, 1, 0, 10)
    assert table.arithmetic == []


def test_a_missing_point_fails_the_layout(tmp_path):
    path = write_report(tmp_path / "a.xlsx", uniform(8, 1), 10)
    book = openpyxl.load_workbook(path)
    book.active.delete_rows(20)
    book.save(path)
    table = step.read_table(path)
    assert table.layout
    assert not table.usable
    assert table.points == {}


def test_text_outside_the_table_fails_the_layout(tmp_path):
    path = write_report(tmp_path / "a.xlsx", uniform(8, 1), 10)
    edit(path, 30, 10, "en anteckning")
    assert any("kolumn 9" in problem for problem in step.read_table(path).layout)


def test_a_fractional_answer_makes_the_table_unusable(tmp_path):
    path = write_report(tmp_path / "a.xlsx", uniform(8, 1), 10)
    edit(path, 17, 5, 7.5)
    table = step.read_table(path)
    assert not table.layout
    assert table.unusable
    assert not table.usable


def test_a_wrong_point_total_is_reported_and_kept(tmp_path):
    path = write_report(tmp_path / "a.xlsx", uniform(8, 1), 10)
    edit(path, 17, 9, 11)
    table = step.read_table(path)
    assert table.usable
    assert table.arithmetic == [
        "Nöt 1: summan stämmer inte",
        "Antal svar stämmer inte med kolumnsummorna",
    ]


def test_a_label_swap_negates_every_contrast(tmp_path):
    announced = step.read_table(write_report(tmp_path / "a.xlsx", uniform(8, 1), 10))
    unannounced = step.read_table(write_report(tmp_path / "u.xlsx", uniform(6, 3), 10))
    cell = step.CountyYear("Testlän", 2024, 10, 10, ("a.xlsx", "u.xlsx"))
    forward = step.contrast(cell, announced, unannounced)
    backward = step.contrast(cell, unannounced, announced)
    assert forward["d"] == pytest.approx(3 / 9 - 1 / 9)
    for key in ("d", "d1", "d2"):
        assert forward[key] == pytest.approx(-backward[key])


def test_a_point_assessed_on_one_side_only_leaves_the_point_comparison(tmp_path):
    answers = uniform(8, 1)
    answers[0] = (0, 0, 10, 0)
    announced = step.read_table(write_report(tmp_path / "a.xlsx", answers, 10))
    unannounced = step.read_table(write_report(tmp_path / "u.xlsx", uniform(6, 3), 10))
    assert step.point_by_point(announced, unannounced) == pytest.approx(3 / 9 - 1 / 9)
    nothing = step.read_table(write_report(tmp_path / "n.xlsx", uniform(0, 0, 10), 10))
    assert step.point_by_point(nothing, unannounced) is None


def test_every_sign_pattern_appears_once_with_the_observed_first():
    patterns = step.sign_patterns(4)
    assert patterns.shape == (16, 4)
    assert len({tuple(row) for row in patterns}) == 16
    assert (patterns[0] == 1).all()


def test_p_and_the_critical_value_match_a_hand_count():
    # |d| = 1..5 gives 32 equally likely sums. Only the all-positive one reaches
    # 15, so p = 1/32 and 15 is the one value within 5 per cent. With the last
    # sign negative T is 5, and 10 of the 32 subsets flip a sum of at most 5.
    outcome = step.randomisation_test({"a": 1, "b": 2, "c": 3, "d": 4, "e": 5}, 1.0)
    assert outcome["monster"] == 32
    assert outcome["T"] == 15
    assert outcome["p"] == pytest.approx(1 / 32)
    assert outcome["q95"] == 15
    mixed = step.randomisation_test({"a": 1, "b": 2, "c": 3, "d": 4, "e": -5}, 1.0)
    assert mixed["T"] == 5
    assert mixed["p"] == pytest.approx(10 / 32)
    assert mixed["q95"] == 15
    assert mixed["lan_med_positiv_skillnad"] == 4


def test_the_selection_is_the_one_the_note_registers():
    cells, totals = step.load_cells(), step.all_types()
    kept = [cell for cell in cells if step.exclusion(cell, totals) is None]
    assert len(kept) == 28
    assert len({cell.county for cell in kept}) == 17
    assert round(sum(cell.weight for cell in kept), 2) == 302.05
    reasons = {(c.county, c.year): step.exclusion(c, totals) for c in cells}
    assert reasons[("Örebro län", 2025)].startswith("fler rutinkontroller")
    assert reasons[("Stockholms län", 2025)].startswith("punkttabellerna")
    assert reasons[("Örebro län", 2024)].startswith("färre än 3")


COUNTIES = [
    "Blekinge län",
    "Dalarnas län",
    "Gotlands län",
    "Gävleborgs län",
    "Hallands län",
    "Jämtlands län",
    "Jönköpings län",
    "Kalmar län",
    "Kronobergs län",
    "Skåne län",
    "Uppsala län",
    "Värmlands län",
]


def synthetic_reports(base, monkeypatch, change=None):
    """Twelve counties' reports and a manifest, with the step pointed at them.

    County i has one point with an extra Nej on each side, so every contrast is
    positive. The last unannounced table repeats the one before it, so G4 takes
    two county-years out and leaves ten. `change` edits the reports before they
    are hashed.
    """
    reports = base / "rapporter"
    reports.mkdir(parents=True)
    routine, manifest = [], []
    for i, county in enumerate(COUNTIES):
        announced, unannounced = uniform(8, 1), uniform(3, 1)
        announced[i], unannounced[i] = (7, 2, 1, 0), (2, 2, 1, 0)
        names = (f"{i} anmälda.xlsx", f"{i} oanmälda.xlsx")
        write_report(reports / names[0], announced, 10)
        write_report(reports / names[1], unannounced, 5, announced=False)
        routine.append(
            {"myndighet": county, "ar": 2024, "aviserade": 10, "oaviserade": 5}
            | {"filer": list(names)}
        )
    (reports / "11 oanmälda.xlsx").write_bytes(
        (reports / "10 oanmälda.xlsx").read_bytes()
    )
    if change:
        change(reports)
    for path in sorted(reports.iterdir()):
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        manifest.append(
            {"path": f"jordbruksverket_C_rutin/rapporter/{path.name}"}
            | {"sha256": digest}
        )
    (base / "rutin.jsonl").write_text(
        "".join(json.dumps(row, ensure_ascii=False) + "\n" for row in routine), "utf-8"
    )
    (base / "manifest.jsonl").write_text(
        "".join(json.dumps(row, ensure_ascii=False) + "\n" for row in manifest), "utf-8"
    )
    monkeypatch.setattr(step, "REPORTS", reports)
    monkeypatch.setattr(step, "ROUTINE", base / "rutin.jsonl")
    monkeypatch.setattr(step, "MANIFEST", base / "manifest.jsonl")
    monkeypatch.setattr(step, "ANSWERS", base / "punktsvar.jsonl")
    monkeypatch.setattr(step, "CONTRASTS", base / "jamforelse.jsonl")
    monkeypatch.setattr(step, "OUTCOME", base / "utfall.jsonl")
    monkeypatch.setattr(step, "provenance", lambda: ("not", "kord", True))
    monkeypatch.setattr(step, "registered_selection", lambda cells, totals: None)
    monkeypatch.setattr(step, "unsaved_outputs", lambda: [])
    monkeypatch.setattr(
        step, "all_types", lambda: {(county, 2024): (99, 99) for county in COUNTIES}
    )
    return base


def read_lines(path):
    return [json.loads(line) for line in path.read_text("utf-8").splitlines()]


def test_a_full_run_on_synthetic_reports(tmp_path, monkeypatch):
    synthetic_reports(tmp_path, monkeypatch)

    assert step.run() == 0

    outcome = read_lines(tmp_path / "utfall.jsonl")
    primary = outcome[0]
    assert primary["analys"] == "primär"
    assert primary["utfall"] == "stöd"
    assert primary["lan_kvar"] == 10
    assert primary["monster"] == 1024
    assert primary["monster_som_nar"] == 1
    assert primary["p"] == pytest.approx(1 / 1024)
    assert primary["T"] == pytest.approx(
        primary["niva_oaviserad"] - primary["niva_aviserad"]
    )
    assert primary["enhet"] == "andel"
    assert primary["T_procentenheter"] == pytest.approx(100 * primary["T"])
    assert all(entry["not_commit"] == "not" for entry in outcome)
    assert all(entry["steget_som_i_notens_commit"] for entry in outcome)
    gates = next(entry for entry in outcome if entry["analys"] == "grindar")
    assert gates["identiska"] == [["10 oanmälda.xlsx", "11 oanmälda.xlsx"]]
    assert len(gates["uteslutna"]) == 2
    assert all("G4" in reason for reason in gates["uteslutna"])
    contrasts = (tmp_path / "jamforelse.jsonl").read_text("utf-8").splitlines()
    assert len(contrasts) == len(COUNTIES)
    answers = (tmp_path / "punktsvar.jsonl").read_text("utf-8").splitlines()
    assert len(answers) == 2 * len(COUNTIES) * len(step.POINTS)


def test_a_changed_report_or_count_stops_the_step(tmp_path, monkeypatch):
    base = synthetic_reports(tmp_path / "g0", monkeypatch)
    edit(base / "rapporter" / "0 anmälda.xlsx", 17, 5, 6)
    with pytest.raises(SystemExit, match="G0"):
        step.run()

    base = synthetic_reports(tmp_path / "g3", monkeypatch)
    routine = read_lines(base / "rutin.jsonl")
    routine[0]["aviserade"] = 11
    (base / "rutin.jsonl").write_text(
        "".join(json.dumps(row, ensure_ascii=False) + "\n" for row in routine), "utf-8"
    )
    with pytest.raises(SystemExit, match="G3"):
        step.run()


def test_an_unsplit_table_and_an_empty_side_leave_the_primary(tmp_path, monkeypatch):
    def change(reports: Path) -> None:
        # Two answers per point and inspection, and no assessed point at all.
        write_report(reports / "0 oanmälda.xlsx", uniform(8, 1, 1), 5, False)
        write_report(reports / "1 oanmälda.xlsx", uniform(0, 0, 5), 5, False)

    synthetic_reports(tmp_path, monkeypatch, change)

    assert step.run() == 0

    outcome = read_lines(tmp_path / "utfall.jsonl")
    reasons = next(e for e in outcome if e["analys"] == "grindar")["uteslutna"]
    assert any(r.startswith("Blekinge län 2024: G5") for r in reasons)
    assert any(r.startswith("Dalarnas län 2024: G6") for r in reasons)
    assert outcome[0]["lan_kvar"] == 8
    assert outcome[0]["utfall"] == "ej prövbar"


def test_a_side_below_the_floor_publishes_no_contrast(tmp_path, monkeypatch):
    one_nej = [(1, 0, 0, 0)] * len(step.POINTS)
    one_nej[0] = (0, 1, 0, 0)
    paths = {
        "a1.xlsx": write_report(tmp_path / "a1.xlsx", uniform(8, 1), 10),
        "u1.xlsx": write_report(tmp_path / "u1.xlsx", one_nej, 1, False),
        "a2.xlsx": write_report(tmp_path / "a2.xlsx", uniform(7, 2), 10),
        "u2.xlsx": write_report(tmp_path / "u2.xlsx", uniform(0, 0, 1), 1, False),
    }
    tables = {name: step.read_table(path) for name, path in paths.items()}
    cells = [
        step.CountyYear("Blekinge län", 2024, 10, 1, ("a1.xlsx", "u1.xlsx")),
        step.CountyYear("Dalarnas län", 2024, 10, 1, ("a2.xlsx", "u2.xlsx")),
    ]
    totals = {(cell.county, 2024): (99, 99) for cell in cells}
    rows = step.gate(cells, totals, tables)
    # In memory the contrast and the gate stay, for the sensitivity row with floor 1.
    assert rows[0]["d"] is not None
    assert rows[1]["grind"].startswith("G6")
    for name in ("ANSWERS", "CONTRASTS", "OUTCOME"):
        monkeypatch.setattr(step, name, tmp_path / f"{name}.jsonl")

    step.write(rows, tables, [], cells)

    published = read_lines(tmp_path / "CONTRASTS.jsonl")
    for row in published:
        assert not {"d", "d1", "d2", "oaviserad"} & row.keys()
        assert row["grind"] is None
        assert "aviserad" in row


def test_the_run_stops_when_the_selection_is_not_the_registered_one(monkeypatch):
    cells, totals = step.load_cells(), step.all_types()
    step.registered_selection(cells, totals)
    monkeypatch.setattr(step, "REGISTERED", (28, 17, 370, 2436, 302.06))
    with pytest.raises(SystemExit, match="urvalet avviker"):
        step.registered_selection(cells, totals)


def git(cwd: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        ["git", "-c", "user.name=test", "-c", "user.email=test@example.com", *args],
        cwd=cwd,
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=True,
    )


def repository(base, monkeypatch):
    """A clone with a bare origin, holding the pinned inputs and a note file."""
    origin, work = base / "origin.git", base / "work"
    base.mkdir(parents=True)
    git(base, "init", "--bare", str(origin))
    git(base, "init", str(work))
    git(work, "remote", "add", "origin", str(origin))
    for name in (*step.PINNED, step.NOTE):
        (work / name).parent.mkdir(parents=True, exist_ok=True)
        (work / name).write_text(f"{name}\n", "utf-8")
    git(work, "add", ".")
    git(work, "commit", "-m", "base")
    git(work, "push", "origin", "HEAD:refs/heads/main")
    monkeypatch.setattr(step, "ROOT", work)
    return work


def add_note(work, with_step):
    note = work / step.NOTE
    note.write_text(note.read_text("utf-8") + step.HEADING + " test\n", "utf-8")
    (work / step.SELF).parent.mkdir(parents=True, exist_ok=True)
    (work / step.SELF).write_text("step\n", "utf-8")
    git(work, "add", step.NOTE, *([step.SELF] if with_step else []))
    git(work, "commit", "-m", "note")


def test_the_guard_refuses_until_the_note_and_the_step_are_on_origin(
    tmp_path, monkeypatch
):
    work = repository(tmp_path / "a", monkeypatch)
    with pytest.raises(SystemExit, match="finns inte i historiken"):
        step.provenance()
    add_note(work, with_step=True)
    with pytest.raises(SystemExit, match="ligger inte på origin/main"):
        step.provenance()
    git(work, "push", "origin", "HEAD:refs/heads/main")
    note, head, as_noted = step.provenance()
    assert note == head
    assert as_noted
    (work / step.SELF).write_text("step, changed\n", "utf-8")
    with pytest.raises(SystemExit, match="skiljer sig därifrån"):
        step.provenance()
    (work / step.SELF).write_text("step\n", "utf-8")
    (work / step.PINNED[1]).write_text("changed\n", "utf-8")
    with pytest.raises(SystemExit, match="underlag"):
        step.provenance()
    git(work, "checkout", "--", step.PINNED[1])
    (work / step.SELF).write_text("step, corrected\n", "utf-8")
    git(work, "commit", "-am", "fix")
    git(work, "push", "origin", "HEAD:refs/heads/main")
    assert step.provenance()[2] is False

    # A note pushed without the step leaves the step untracked, and unpinned.
    work = repository(tmp_path / "b", monkeypatch)
    add_note(work, with_step=False)
    git(work, "push", "origin", "HEAD:refs/heads/main")
    with pytest.raises(SystemExit, match="committades inte"):
        step.provenance()
