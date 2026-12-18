"""Unit tests for the small functions the later pipeline steps rest on.

Synthetic input only. Nothing here reads a delivery, the correspondence on
disk or step 56's pinned files, and nothing runs an analysis.
"""

import datetime
import importlib.util
import sys
from datetime import date
from pathlib import Path

import openpyxl
import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

import open_items  # noqa: E402


def load_step(file: str, name: str):
    """Import a numbered pipeline step, whose name is not an identifier."""
    spec = importlib.util.spec_from_file_location(name, ROOT / "pipeline" / file)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


correspondence = load_step("44_build_correspondence.py", "build_correspondence")
outgoing = load_step("52_build_outgoing_row.py", "build_outgoing_row")
mix = load_step("54_inspection_mix.py", "inspection_mix")
routine = load_step("55_routine_notice.py", "routine_notice")
within = load_step("56_within_county_notice.py", "within_county_notice_units")


class TestRoutineRange:
    """Step 54: the bounds on the routine share of unannounced inspections."""

    def test_all_unannounced_fit_inside_routine(self):
        count, low, high = mix.routine_range(0.5, 10, 100)
        assert count == 50
        assert low == 0
        assert high == pytest.approx(0.2)

    def test_more_unannounced_than_other_types_forces_a_floor(self):
        _, low, high = mix.routine_range(0.5, 70, 100)
        assert low == pytest.approx(20 / 50)
        assert high == 1

    def test_the_bounds_never_leave_zero_to_one(self):
        for unannounced in range(0, 101, 10):
            _, low, high = mix.routine_range(0.3, unannounced, 100)
            assert 0 <= low <= high <= 1


def write_report(path: Path, **override) -> Path:
    """A report with the header block step 55 reads, and nothing else."""
    fields = {
        "Checklista": "Nötkreatur",
        "Länsbokstav": "H",
        "Kontrolltypgrupp": "Normalkontroll",
        "Aviserad": "JA",
        "Kontrolldatum fr.o.m": datetime.datetime(2024, 1, 1),
        "Kontrolldatum t.o.m": datetime.datetime(2024, 12, 31),
        "Antal gånger checklista använd": 12,
    }
    fields.update(override)
    book = openpyxl.Workbook()
    sheet = book.active
    for key, value in fields.items():
        sheet.append([key, value])
    for kind in routine.TYPES:
        sheet.append(["Kontrolltyp", kind])
    book.save(path)
    return path


class TestReadReport:
    """Step 55: one report's parameters, checked before the count is used."""

    def test_a_clean_report_reads_back(self, tmp_path):
        path = write_report(tmp_path / "H 2024 anmälda rapport.xlsx")
        assert routine.read_report(path) == {
            "lansbokstav": "H",
            "ar": 2024,
            "aviserad": True,
            "anvandningar": 12,
            "fil": "H 2024 anmälda rapport.xlsx",
        }

    def test_a_file_name_that_contradicts_the_field_stops(self, tmp_path):
        path = write_report(tmp_path / "H 2024 oanmälda rapport.xlsx")
        with pytest.raises(SystemExit, match="säger olika"):
            routine.read_report(path)

    def test_a_part_year_stops(self, tmp_path):
        path = write_report(
            tmp_path / "H 2024 anmälda rapport.xlsx",
            **{"Kontrolldatum t.o.m": datetime.datetime(2024, 6, 30)},
        )
        with pytest.raises(SystemExit, match="helt år"):
            routine.read_report(path)

    def test_another_checklist_stops(self, tmp_path):
        path = write_report(tmp_path / "H 2024 anmälda rapport.xlsx", Checklista="Gris")
        with pytest.raises(SystemExit, match="checklistan"):
            routine.read_report(path)


class TestIncomingText:
    """Step 44: what the register keeps of an authority's letter."""

    def test_a_named_signature_is_cut_and_the_greeting_kept(self):
        text = (
            "Hej!\n\nHär kommer handlingarna.\n\n"
            "Med vänlig hälsning\nTesta Testsson\nhandläggare"
        )
        body, cut = correspondence.strip_signature(text)
        assert cut
        assert body.endswith("Med vänlig hälsning")
        assert "Testsson" not in body

    def test_a_unit_signature_stays(self):
        text = "Hej!\n\nVill du ha dem här?\n\nMed vänlig hälsning\nDjurenheten"
        body, cut = correspondence.strip_signature(
            text, judgement="befattning eller enhet"
        )
        assert not cut
        assert body.endswith("Djurenheten")

    def test_a_one_word_signature_without_a_judgement_stops(self):
        text = "Hej!\n\nMed vänlig hälsning\nDjurenheten"
        with pytest.raises(SystemExit, match="bedomning"):
            correspondence.strip_signature(text, message="x")

    def test_normalise_drops_link_lines_and_says_so(self):
        text = (
            "Hej!\n\nSvar nedan.\n\nMed vänlig hälsning\nDjurenheten\n"
            "<https://www.lansstyrelsen.se/kalmar.html>"
        )
        body, taken = correspondence.normalise(text, judgement="befattning eller enhet")
        assert "https://" not in body
        assert any("länkar" in item for item in taken)


# Built at run time, so that the guards against committed addresses and
# identity numbers have nothing to find in this file.
SENDER = "@".join(("a", "example.se"))


class TestOutgoingCut:
    """Step 52: what the register keeps of a letter the project sent."""

    def test_the_quoted_history_goes_and_the_signature_stays(self):
        text = (
            "Hej!\n\nJa tack.\n\nMed vänliga hälsningar\nMartin Blomqvist\n\n"
            f"On Tue, Dec 15, 2026 09:33 AM, Någon <{SENDER}> wrote:\n\n> Hej"
        )
        body, omitted = outgoing.cut(text)
        assert body.endswith("Martin Blomqvist")
        assert "wrote:" not in body
        assert omitted

    def test_a_personal_identity_number_is_masked(self):
        number = "-".join(("19800101", "1234"))
        body, omitted = outgoing.cut(f"Personnummer {number} står här.")
        assert number not in body
        assert omitted


class TestBounds:
    """Step 56, D3: what the answers allow for the share with a deficiency."""

    def table(self, points):
        return within.Table(file="x.xlsx", points=points)

    def test_upper_and_lower_bound_from_nej_counts(self):
        tables = [
            (self.table({"1": (8, 2, 0, 0, 10), "2": (7, 3, 0, 0, 10)}), 10),
        ]
        result = within.bounds(tables)
        assert result["ovre"] == pytest.approx(5 / 10)
        assert result["nedre"] == pytest.approx(3 / 10)
        assert result["celler_med_nedre_grans"] == 1

    def test_a_point_assessed_more_than_used_drops_the_lower_bound(self):
        tables = [(self.table({"1": (9, 3, 0, 0, 12)}), 10)]
        result = within.bounds(tables)
        assert result["nedre"] is None
        assert result["celler_med_nedre_grans"] == 0

    def test_no_tables_give_no_bounds(self):
        assert within.bounds([])["ovre"] is None


class TestWorkingDays:
    """open_items: the deadlines in P4 and P5 count working days."""

    def test_a_weekend_is_skipped(self):
        friday = date(2026, 12, 11)
        assert open_items.add_working_days(friday, 1) == date(2026, 12, 14)
        assert open_items.working_days_between(friday, date(2026, 12, 14)) == 1

    def test_the_two_functions_agree(self):
        start = date(2026, 12, 15)
        for count in range(0, 12):
            end = open_items.add_working_days(start, count)
            assert open_items.working_days_between(start, end) == count

    def test_no_days_before_the_start(self):
        assert (
            open_items.working_days_between(date(2026, 12, 15), date(2026, 12, 1)) == 0
        )
