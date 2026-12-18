"""What each request is waiting for, derived from the protocol log alone.

The log records events. This module turns them into obligations: for every
request, who moved last, whether the protocol puts the next move on us, and
when that move is due. It exists because a list carried in someone's head
fails silently, and because an event that was never logged is invisible to
any check that starts from the log.

That last point is the limitation to keep in view: this reads the log, and the
mailbox lies outside its reach. It answers the question "given what is logged,
what is open". The question "is the log complete" it leaves alone, and
completeness is established by walking the authority's threads and comparing
them against the log, which is a human step.

Deadlines follow docs/BEGARANMALL.md: P2 at day 5 and P3 at day 10 for a
request with no contact at all, P4 within one working day of a clarifying
question, P5 within three working days of a fee notice, and P10 at day 40 for
everything still open. Tillämpningsnot 4 made P8 selective, so a masked
delivery is reported as information and never as a due item. Tillämpningsnot 5
turns on conduct that cannot be read off an event name, so a general policy
document sent instead of a decision is flagged for judgement, and nothing is
scheduled from it.

Tillämpningsnot 3 also decides when a request is finished, and a request whose
decision has been asked for and left unanswered is not: delivery of the part that
could be delivered does not settle the part that was refused.

Working days are Monday to Friday. Public holidays are not modelled, which
matters from Christmas onwards, with August untouched; the effect is that a
deadline can be reported one or two days earlier than it truly falls.

Usage:
    python src/open_items.py
"""

from __future__ import annotations

import json
import sys
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LOG = ROOT / "data" / "protokoll_logg.jsonl"

DAY_ZERO = date(2026, 8, 3)
PUBLICATION_DAY = 40
# What the protocol and the ADRs tell the project to do, and has not been
# done. The log records what happened; this records what was promised. It
# exists because KR Jönköping 549-19 was to be requested "samtidigt" with the
# Sundsvall ruling on 2 August 2026, the instruction was rewritten to "before
# publication" the next day without the deferral being declared, and nothing
# surfaced it for 36 days. The report shows what authorities owe us; without
# this it shows nothing of what we owe ourselves.
PLEDGES = LOG.parent / "atagande.jsonl"
# The decisions we have appealed. The register carries the case number the
# court gave it, so the running cases are derivable and do not have to be
# remembered.
DECISIONS = LOG.parent / "beslut.jsonl"

# A court that uses förenklad delgivning deems a document served two weeks
# after it was sent, whether or not it was read, so a letter nobody opens still
# starts a deadline. Kammarrätten i Stockholm's leaflet in case 6901-26 says it
# in those words and instructs the recipient to check the post "minst varannan
# vecka". The report cannot read the mailbox, so it watches the one thing it
# can: when a sweep of it was last logged. The rule exists because Länsstyrelsen
# i Gotlands decision of 28 August 2026 sat unread for 25 days and only surfaced
# through the authority's reminder, which a court under förenklad delgivning
# would never have sent.
SWEEP_EVENT = "brevlådan genomgången"
SWEEP_DAYS = 14
# A pledge that waits for a new decision tightens the interval. P8 gives three
# working days to answer a decision, so a decision that sat unread for 14 days
# would already be late. Three calendar days is never longer than three
# working days.
TIGHT_SWEEP_PLEDGES = frozenset({"kalmar-ny-provning"})
TIGHT_SWEEP_DAYS = 3

# Who moved. An event name that is in neither set is a hole in this mapping,
# and the report says so rather than guessing a side.
OURS = frozenset(
    {
        "avsändning",
        # Our answer to an authority's question about the denominator. It sits
        # on the P11 track rather than on a request, since note 7 keeps the two
        # apart, but it is still ours and must be placeable.
        "svar på förtydligandefråga om nämnaren",
        "avsmalningssvar",
        "avstående",
        "avstående från överklagande",
        # A decision the authority offered and the protocol chose not to ask
        # for, under note 4. Kept apart from the plain waiver, which the site
        # reads as a fee stop.
        "avstående från beslutsbegäran",
        "överklagande",
        # Our written comment in a pending case, filed on the court's own
        # invitation. The court's deadline is not a protocol deadline and is
        # tracked in data/atagande.jsonl.
        "yttrande till kammarrätten",
        "beslutsbegäran",
        "beslutsbegäran och fråga om uttagets fullständighet",
        "beslutsbegäran upprepad",
        "delgivningskvitto",
        "förfrågan om beskedets innebörd",
        "förfrågan om fjäderfätäckning",
        "förfrågan om länsuppdelning",
        "förfrågan om uttagets fullständighet",
        "förfrågan om elektroniskt utlämnande",
        "förnyad begäran om avgiftsbeslut",
        "förtydligande",
        # The pre-publication packet under P12, sent to the authority as a
        # whole, and a correction to one that has already gone out.
        "P12-paket avsänt",
        "rättelse av P12-paket",
        "svar på invändning mot P12-paket",
        "påminnelse",
        "svar på förtydligandefråga",
        "svar på förtydligandefråga och accept av elektronisk leverans",
        # P11's denominator question, sent on day 40 to all 21 county boards.
        # It is not one of the 43 requests and carries no deadline of its own;
        # tillämpningsnot 7 gives it one reminder and then records the
        # denominator as missing.
        "nämnarfråga",
        # A request for a decision that lapsed on a condition we set in writing
        # ourselves. Kalmar B is the case: on 13 August 2026 the letter said the
        # request for a fee decision lapses if the documents are released
        # electronically without a fee, and they were, an hour and fifty-five
        # minutes later. It ends the decision track without a decision.
        "beslutsbegäran förfallen",
        # A letter that withdraws an incorrect statement in an earlier letter of
        # ours. It asks the authority for nothing and starts no clock.
        "rättelse",
        # Our answer to an authority that says the documents were already sent.
        "svar på besked om tidigare leverans",
    }
)
THEIRS = frozenset(
    {
        "arbetsbesked",
        # An authority's question about the denominator, kept apart from a P4
        # question about the requests themselves.
        "förtydligandefråga om nämnaren",
        "autosvar",
        "avgift kvarstår",
        "avgiftsbesked",
        "avgiftsbesked och erbjudande om maskad elektronisk leverans",
        "avgiftsbesked och förtydligande",
        # A plain statement of what the register can and cannot produce,
        # with no question attached, so no P4 clock starts.
        "besked om uttagets omfattning",
        "besked om uttagets omfattning och förtydligandefråga",
        "avgiftsbeslut mottaget",
        "avgiftsbeslut vägrat",
        "besked",
        "besked om att dimension 1 inte kan tas fram",
        "delvis avslag och kompletterande leverans",
        "autosvar på P12-paket",
        "besked om vidarebefordran",
        "diarieföringsbesked",
        "förnyat avgiftserbjudande",
        "förtydligandefråga",
        "förtydligandefråga och avgiftsbesked",
        "förtydligandefråga upprepad",
        "leverans",
        "manuellt svar",
        "svar på P12-paket",
        # The court's judgment on an appeal. It ends the appeal track: the
        # next instance is the Supreme Administrative Court and needs leave to
        # appeal, which is the project's own move on its own clock and is
        # tracked with the other obligations rather than here.
        "dom i kammarrätten",
        # The court's notice that the judgment counts as served on a stated
        # day. Nothing is asked of us by the protocol; the appeal clock it
        # starts is the project's own and sits with the other obligations.
        "meddelande om förenklad delgivning",
        # The court registering an appeal and giving it a case number. The
        # sender is the kammarrätt where the county would be, but the event
        # belongs to
        # the request whose decision was appealed, and nothing is asked of us.
        "målregistrering i kammarrätten",
        # The court sending in what it has received and offering a chance to
        # comment. It does ask something of us, but not on any protocol clock:
        # the deadline is the court's own and is tracked in data/atagande.jsonl
        # with the other obligations the project owes rather than owes to it.
        "underrättelse från kammarrätten",
        # The authority passing an appeal on to the court after finding it in
        # time. It ends the authority's own part of the appeal and asks
        # nothing of us, so it starts no clock here.
        "överlämnande till kammarrätten",
        # The authority asking again for a delgivningskvitto it has not
        # had. It puts the receipt on us, but on the authority's own date
        # and outside every protocol clock.
        "påminnelse om delgivning",
        # An authority answering that the documents were already sent, in
        # response to P10's last reminder. It asks nothing on a protocol clock.
        "besked om tidigare leverans",
        # The authority's reply to a clarification of ours. It stood in OURS
        # until 26 October 2026, when the outgoing register began deriving its
        # letter list from this set and asked the mailbox for a letter that was
        # never sent. The one event of this type, Östergötland on 7 August 2026
        # at 13:27, is message 19fdbfa9f82f4402, and the mailbox has it as
        # incoming from the county's own functional address. The name of the
        # event reads either way; the direction does not.
        "svar på förtydligande",
        # An answer to P11's denominator question.
        "svar på nämnarfrågan",
        "mottagningsbesked",
        # A delivery that replaces a defective one. Distinct from "leverans"
        # because it does not start the collection, it repairs it, and the
        # distinction has to survive in the published log.
        "rättad leverans",
        # A delivery that arrives as its own message after the notice that
        # announced it. Jordbruksverket sent the completed spreadsheet sixteen
        # minutes after the letter that explained it, and the log had the
        # notice and the archiving but not the message's own arrival.
        "kompletterande leverans",
        # A written, appealable refusal, which is what P8 asks for. It ends
        # the decision track and starts P9's own clock.
        "avslagsbeslut mottaget",
        # The same thing where the authority also released more: it ends the
        # decision track and starts P9's clock exactly as a plain refusal does.
        "delvis avslagsbeslut mottaget",
        "riktlinje bifogad",
        # The authority explaining how its own extract is built, here that a
        # row is one animal keeper where a control would be the unit. It
        # answers nothing that was asked, so it closes no open question, but it
        # is their move.
        "svar om uttagets uppbyggnad",
        "taxebeslut bifogat",
    }
)
INTERNAL = frozenset(
    {
        "kompletterande leverans arkiverad",
        "leverans arkiverad",
        # Our own finding that nothing is outstanding on a track, written with
        # the authority's own words and what lies in data/leveranser.
        "leverans fullgjord",
        # A test condition written down before its outcome is known, so that
        # the bar cannot be moved to meet the result. "förregistrering" is the
        # same event under a shorter name, used from 5 September 2026; the
        # longer one stays because rows already carry it and the log is never
        # rewritten.
        "förregistrerat prövningsvillkor",
        "förregistrering",
        # What such a condition resolved to, kept apart from the condition
        # itself so that the two can be read against each other.
        "utfall",
        # The layout check a pre-registered analysis runs before it reads any
        # answer, logged apart from the outcome. Internal: it asks nothing of
        # any authority.
        "layoutkontroll",
        # Personal data found inside the repository, and what was done about
        # it. Internal, since no authority owes anything on it.
        "personuppgift",
        "protokollavvikelse",
        # P0b's flag, recorded as an event so that it is readable by field and
        # not only as prose inside a notering. It marks an authority that
        # handles both requests as one; the response time is then attributed to
        # both, while the class measures stay per document class.
        "sammanslagning enligt P0b",
        # A full pass through the mailbox, thread by thread, logged so that the
        # interval between passes is visible. Internal: nothing is owed to
        # anyone by it.
        SWEEP_EVENT,
        # An open legal question in BEGARANMALL section 11 read against the
        # statute itself and written into docs/VERIFIERAT.md. Internal: it
        # closes a pledge of ours and asks nothing of any authority.
        "rättsfråga verifierad",
        # A surface opened on publication day: the repository, the website, the
        # dataset. Internal, since publication asks nothing of any authority
        # and the reply period it waited for had already run.
        "publicering",
        # A letter built and checked but not yet sent, logged so that the day
        # the text was fixed is readable apart from the day it went out.
        # Internal: nothing has reached an authority yet.
        "förberedelse",
        "tillämpningsnot skriven",
        # A choice the project makes about itself, written down on the day it
        # is made: what the dataset is, which day the surfaces open. Internal,
        # since no authority owes anything on it and no deadline runs from it.
        "beslut",
    }
)

# Aggregate rows describe a batch or the project itself, with no single request
# among them.
# "länsstyrelserna" is the same thing under a word invented on 5 September 2026
# for seven rows about the conditions layer. The log is append-only, so the word
# stays and is read here; new internal rows use "samtliga".
# The last two are my own slip of 28 September 2026: the class belongs in
# begaran and the aggregate word alone in myndighet, and two internal rows
# carry it the other way. The log is append-only, so the reader absorbs the
# spelling instead of the rows being rewritten.
NOT_A_REQUEST = frozenset(
    {"flera", "länsstyrelserna", "samtliga", "samtliga B", "samtliga A+B"}
)

# An authority event that puts the next move on us, with its deadline in
# working days. Longest key first, so a compound name matches its own rule.
ANSWER_DUE = (
    ("besked om uttagets omfattning och förtydligandefråga", 1, "P4"),
    ("förtydligandefråga och avgiftsbesked", 1, "P4"),
    ("avgiftsbesked och förtydligande", 1, "P4"),
    ("förtydligandefråga upprepad", 1, "P4"),
    ("förtydligandefråga", 1, "P4"),
    ("avgiftsbesked och erbjudande om maskad elektronisk leverans", 3, "P5"),
    ("avgiftsbesked", 3, "P5"),
    ("avgift kvarstår", 3, "P5"),
    ("förnyat avgiftserbjudande", 3, "P5"),
)

# Conduct that tillämpningsnot 5 covers. Whether the note applies depends on
# what came before and on whether a jurist has the question, so this is a
# prompt for judgement rather than a deadline.
JUDGEMENT = frozenset({"riktlinje bifogad", "taxebeslut bifogat"})

# Events that end the decision track behind a declined request, so that
# tillämpningsnot 3 counts it as finished rather than as still running.
DECISION_CLOSERS = frozenset(
    {
        "avgiftsbeslut mottaget",
        "avgiftsbeslut vägrat",
        "avslagsbeslut mottaget",
        "delvis avslagsbeslut mottaget",
        "beslutsbegäran förfallen",
    }
)

# P9 runs on calendar days where the rest runs on working days: the appeal is
# sent within 14
# calendar days of delfåendet although the statutory limit is three weeks.
# Kept apart from ANSWER_DUE so that neither rule can borrow the other's
# clock, which would move a deadline without anyone editing it.
APPEAL_DUE = (
    ("avslagsbeslut mottaget", 14, "P9"),
    ("delvis avslagsbeslut mottaget", 14, "P9"),
)

# What actually ends an appeal window. Acknowledging service does not: the
# authority asks for a receipt, the receipt is our event, and treating any
# event of ours as an answer made the P9 deadline disappear from the report
# the moment the receipt was logged. Only appealing, or deciding not to,
# closes the window.
APPEAL_CLOSERS = frozenset({"överklagande", "avstående från överklagande"})

# Asking the authority to try the question and issue an appealable decision
# opens a track of its own. Tillämpningsnot 3 requires every request to have
# reached a slutstatus before publication, and a request whose decision is
# still owed has not. Delivery does not settle it: a sammanställning can be
# handed over in part while the refused part is under decision, which is
# exactly where Jordbruksverket C stood on 2026-08-17.
DECISION_REQUESTS = frozenset(
    {
        "beslutsbegäran",
        "beslutsbegäran och fråga om uttagets fullständighet",
        "beslutsbegäran upprepad",
        "förnyad begäran om avgiftsbeslut",
    }
)

# A delivery whose own note says more is coming is not a finished delivery.
PARTIAL_MARK = "inte avslutad"

# What lifts that mark again. The log is append-only, so a row written while
# more was expected keeps its wording for ever, and the arrival of the rest is
# a later row. Without this the flag could only ever be set, which would make
# a closed collection unreadable from the instrument: on 30 September 2026 two
# of Södermanland's tracks and Västmanland's class A still counted as open
# although every document was on disk. The event also carries the case where
# an authority merged A and B under P0b, so one class holds every delivery row
# and the other has none of its own.
DELIVERY_COMPLETED = frozenset({"leverans fullgjord"})


def working_days_between(start: date, end: date) -> int:
    """Working days after start up to and including end."""
    if end <= start:
        return 0
    days = 0
    current = start
    while current < end:
        current += timedelta(days=1)
        if current.weekday() < 5:
            days += 1
    return days


def add_working_days(start: date, count: int) -> date:
    """The date count working days after start."""
    current = start
    while count:
        current += timedelta(days=1)
        if current.weekday() < 5:
            count -= 1
    return current


def load(path: Path = LOG) -> list[dict]:
    """Every logged event, in logged order."""
    return [json.loads(line) for line in path.read_text("utf-8").splitlines()]


def pledges(path: Path = PLEDGES) -> list[dict]:
    """Every obligation the project has written down for itself."""
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text("utf-8").splitlines() if line]


def unmapped(rows: list[dict]) -> set[str]:
    """Event names that belong to no side, which the report must not guess."""
    known = OURS | THEIRS | INTERNAL
    return {row["handelse"] for row in rows if row["handelse"] not in known}


# P11 is a follow-up question, outside the 43 requests: tillämpningsnot 7
# says so in as many words, and adds that it carries no deadline of its own.
# Logged under begaran "A+B" its events landed on the request tracks, where they
# reopened requests that were delivered weeks ago and invented a P4 deadline the
# note denies: Halland's question on 29 September and Västerbotten's on
# 30 September each took two finished requests back to "kräver dig", which is
# the very reading that decides when the collection is closed.
P11_EVENTS = frozenset(
    {
        "nämnarfråga",
        "svar på nämnarfrågan",
        "förtydligandefråga om nämnaren",
        "svar på förtydligandefråga om nämnaren",
    }
)

# The two rows written before the event names above existed. The log is
# append-only, so the reader carries the exception rather than the rows being
# rewritten, the same way the malformed aggregate names are absorbed above.
# Each is matched on authority, date and time, so no later row can slip in.
P11_SUPERSEDED = frozenset(
    {
        ("Länsstyrelsen i Halland", "2026-09-29", "09:59"),
        # The answer to the question on the row above, written the same day and
        # under the same old name. Without it the P12 packet could not see that
        # the county's question had been answered and said so in the letter.
        ("Länsstyrelsen i Halland", "2026-09-29", "16:22:13"),
        ("Länsstyrelsen i Västerbotten", "2026-09-30", "10:42"),
    }
)


def is_p11(row: dict) -> bool:
    """Whether an event belongs to the denominator question rather than a request."""
    if row["handelse"] in P11_EVENTS:
        return True
    return (row["myndighet"], row["datum"], row["klockslag"]) in P11_SUPERSEDED


# P12 is the packet sent to each authority before publication. It belongs to
# the authority rather than to one of the 43 requests: it carries both classes at
# once, and its three weeks are the project's own undertaking in
# tillämpningsnot 8 rather than a P1 or P4 deadline. Logged on the request tracks
# these events would reopen requests that closed in August, which is the error
# tillämpningsnot 7 fixed for P11.
P12_EVENTS = frozenset(
    {
        "P12-paket avsänt",
        "rättelse av P12-paket",
        "svar på invändning mot P12-paket",
        "svar på P12-paket",
        "autosvar på P12-paket",
        "besked om vidarebefordran",
    }
)


def is_p12(row: dict) -> bool:
    """Whether an event belongs to the P12 packet rather than a request."""
    return row["handelse"] in P12_EVENTS


def packet_track(rows: list[dict]) -> dict[str, list[dict]]:
    """The P12 events per authority, kept apart from the 43 requests."""
    track: dict[str, list[dict]] = {}
    for row in rows:
        if row["myndighet"] in NOT_A_REQUEST or not is_p12(row):
            continue
        track.setdefault(row["myndighet"], []).append(row)
    return track


def denominator_track(rows: list[dict]) -> dict[str, list[dict]]:
    """The P11 events per authority, kept apart from the 43 requests."""
    track: dict[str, list[dict]] = {}
    for row in rows:
        if row["myndighet"] in NOT_A_REQUEST or not is_p11(row):
            continue
        track.setdefault(row["myndighet"], []).append(row)
    return track


# A request made after the collection closed, outside the 43: tillämpningsnot
# 11. Its flag in begaran keeps its events off request C's track, which reached
# its final status in September and would otherwise reopen on the first reply,
# and keeps its response time from ever being read beside the 43.
AFTER_CLOSE = frozenset({"C-rutin"})


def is_after_close(row: dict) -> bool:
    """Whether an event belongs to a request made after the collection closed."""
    return row["begaran"] in AFTER_CLOSE


def after_close_lines(rows: list[dict]) -> list[str]:
    """The requests made after the collection closed, one line each."""
    tracks: dict[tuple[str, str], list[dict]] = {}
    for row in rows:
        if is_after_close(row):
            tracks.setdefault((row["myndighet"], row["begaran"]), []).append(row)
    if not tracks:
        return []
    lines = ["", "EFTER INSAMLINGEN, tillämpningsnot 11, utanför de 43"]
    for (authority, flag), events in sorted(tracks.items()):
        events = sorted(events, key=lambda e: (e["datum"], e["klockslag"]))
        last = events[-1]
        lines.append(f"  {authority} {flag}: senast {last['handelse']} {last['datum']}")
    return lines


def by_request(rows: list[dict]) -> dict[tuple[str, str], list[dict]]:
    """Events per request, expanding rows that cover more than one class.

    A track whose events are all internal is not a request. Every request opens
    with an avsändning, so nothing real is lost, and without this a row about
    the project's own work builds a request that nobody ever sent: on
    5 September 2026 seven such rows produced a phantom item under a P3 deadline
    19 days overdue, at the top of the list that says what to do next.
    """
    tracks: dict[tuple[str, str], list[dict]] = {}
    for row in rows:
        if (
            row["myndighet"] in NOT_A_REQUEST
            or is_p11(row)
            or is_p12(row)
            or is_after_close(row)
        ):
            continue
        for klass in row["begaran"].split("+"):
            tracks.setdefault((row["myndighet"], klass), []).append(row)
    return {
        key: events
        for key, events in tracks.items()
        if any(event["handelse"] not in INTERNAL for event in events)
    }


def decisions(path: Path = DECISIONS) -> list[dict]:
    """The decision register, or an empty list before the first decision."""
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text("utf-8").splitlines() if line]


def running_cases(path: Path = DECISIONS) -> list[dict]:
    """Appealed decisions whose case has a number and no ruling yet.

    A case leaves this list when its row gets a `dom_datum`, so the report
    never asks about a case that is over, and a ruling cannot be left out of
    the register without the case staying on the list. The register has
    always written `dom_datum`. Until the audit of 11 December 2026 found it,
    this read a field the register never carried, so every ruled case stayed
    on the list.
    """
    return [
        row
        for row in decisions(path)
        if row.get("malnummer") and not row.get("dom_datum")
    ]


def sweep_interval(path: Path = PLEDGES) -> int:
    """Days allowed between two passes through the mailbox."""
    waiting = {pledge["id"] for pledge in pledges(path) if pledge["status"] == "väntar"}
    return TIGHT_SWEEP_DAYS if waiting & TIGHT_SWEEP_PLEDGES else SWEEP_DAYS


def last_sweep(rows: list[dict]) -> date | None:
    """The date of the most recently logged pass through the mailbox."""
    dates = [row["datum"] for row in rows if row["handelse"] == SWEEP_EVENT]
    return max((date.fromisoformat(d) for d in dates), default=None)


def answer_deadline(handelse: str) -> tuple[int, str] | None:
    """Working days allowed and the protocol step, for an event we must answer."""
    for name, days, step in ANSWER_DUE:
        if handelse == name:
            return days, step
    return None


def appeal_deadline(handelse: str) -> tuple[int, str] | None:
    """Calendar days allowed and the step, for a refusal we may appeal."""
    for name, days, step in APPEAL_DUE:
        if handelse == name:
            return days, step
    return None


def state(events: list[dict], today: date) -> dict:
    """What one request is waiting for.

    The log is append-only, so an event logged late stands after events that
    happened later. Every "last" below is the last in time, not in the log.
    """
    events = sorted(events, key=lambda e: (e["datum"], e["klockslag"]))
    deliveries = [e for e in events if e["handelse"] == "leverans"]
    completed = any(e["handelse"] in DELIVERY_COMPLETED for e in events)
    delivered = bool(deliveries) or completed
    partial = (
        any(PARTIAL_MARK in (e.get("notering") or "").lower() for e in deliveries)
        and not completed
    )
    fee_stopped = any("avgiftsstoppad" in (e.get("notering") or "") for e in events)
    # Not filtered on THEIRS: a decision track also ends when the request for a
    # decision lapses on a condition the applicant set in writing, which is our
    # own event rather than theirs.
    decision_closed = any(e["handelse"] in DECISION_CLOSERS for e in events)
    # A decision that has been asked for and left unanswered leaves the request
    # running, however much of it was delivered.
    asked = [e for e in events if e["handelse"] in DECISION_REQUESTS]
    answered_at = [
        (e["datum"], e["klockslag"])
        for e in events
        if e["handelse"] in DECISION_CLOSERS
    ]
    decision_pending = bool(asked) and not any(
        when > (asked[-1]["datum"], asked[-1]["klockslag"]) for when in answered_at
    )
    contacted = any(
        e["handelse"] in THEIRS and e["handelse"] != "autosvar" for e in events
    )
    theirs = [e for e in events if e["handelse"] in THEIRS]
    ours = [e for e in events if e["handelse"] in OURS]
    substantive = [e for e in events if e["handelse"] not in INTERNAL]
    last_theirs = theirs[-1] if theirs else None
    last_ours = ours[-1] if ours else None

    item: dict = {
        "delivered": delivered and not partial,
        "partial": partial,
        "fee_stopped": fee_stopped,
        # Tillämpningsnot 3: a request is finished when it is delivered in
        # full, or the copies were declined and the decision track has ended.
        "closed": ((delivered and not partial) or (fee_stopped and decision_closed))
        and not decision_pending,
        "decision_pending": decision_pending,
        "last_event": substantive[-1] if substantive else events[-1],
        "waiting_on": "myndigheten",
        "due": None,
        "step": None,
        "note": None,
    }

    if last_theirs is None:
        item["silent_since"] = date.fromisoformat(events[0]["datum"])
        if not contacted:
            day = working_days_between(DAY_ZERO, today)
            item["step"] = "P3" if day >= 10 else "P2"
            item["due"] = add_working_days(DAY_ZERO, 10 if day >= 10 else 5)
            item["waiting_on"] = "dig"
            item["note"] = "ingen kontakt alls för denna begäran"
        return item

    answered = last_ours is not None and (
        (last_ours["datum"], last_ours["klockslag"])
        > (last_theirs["datum"], last_theirs["klockslag"])
    )
    # The appeal clock belongs to the decision. Whatever the authority
    # happened to send last. A delgivningspåminnelse or an autosvar logged
    # after a refusal would otherwise stand as the last event and silence P9's
    # deadline: Gotland 3287-2026 was received on 28 August 2026, read on
    # 22 September, and the report said the decision had not been issued.
    last_decision = next(
        (e for e in reversed(theirs) if appeal_deadline(e["handelse"])), None
    )
    appeal = appeal_deadline(last_decision["handelse"]) if last_decision else None
    appeal_closed = last_decision is not None and any(
        e["handelse"] in APPEAL_CLOSERS
        and (e["datum"], e["klockslag"])
        > (last_decision["datum"], last_decision["klockslag"])
        for e in events
    )
    deadline = answer_deadline(last_theirs["handelse"])
    if appeal and not appeal_closed:
        days, step = appeal
        item["waiting_on"] = "dig"
        item["step"] = step
        item["due"] = date.fromisoformat(last_decision["datum"]) + timedelta(days=days)
        item["note"] = "avslagsbeslut, pröva P9:s kriterier"
        # The decision is what requires the move, so it is what the line
        # names, however many acknowledgements have been logged since.
        item["last_event"] = last_decision
    elif deadline and not answered:
        days, step = deadline
        item["waiting_on"] = "dig"
        item["step"] = step
        item["due"] = add_working_days(date.fromisoformat(last_theirs["datum"]), days)
    elif last_theirs["handelse"] in JUDGEMENT and not answered:
        item["waiting_on"] = "dig"
        item["note"] = "generellt styrdokument i stället för beslut, bedöm not 5"
    elif last_theirs["handelse"] == "leverans" and "mask" in (
        last_theirs.get("notering") or ""
    ):
        item["note"] = "maskad leverans, P8 tillämpas urvalsvis enligt not 4"

    # A request is not finished while the protocol owes a move on it. P9's
    # appeal window is the only case where a delivered request whose decision
    # has arrived still requires something from us, and a request listed as
    # finished is a request nobody looks at again.
    if item["waiting_on"] == "dig":
        item["closed"] = False

    item["silent_since"] = date.fromisoformat(events[-1]["datum"])
    return item


# Tillämpningsnot 7 for P11: one reminder ten working days after the question,
# and if the answer still fails to come, ten more before the denominator is
# recorded as missing. The note adds that it is never estimated.
P11_REMINDER_DAYS = 10
P11_SILENCE_DAYS = 10


def denominator_lines(rows: list[dict], today: date) -> list[str]:
    """The state of the denominator question, which has no deadline of its own."""
    track = {
        authority: sorted(events, key=lambda e: (e["datum"], e["klockslag"]))
        for authority, events in denominator_track(rows).items()
    }
    if not track:
        return []
    asked = {
        authority: events[0]["datum"]
        for authority, events in track.items()
        if any(e["handelse"] == "nämnarfråga" for e in events)
    }
    answered = {
        authority
        for authority, events in track.items()
        if any(e["handelse"] == "svar på nämnarfrågan" for e in events)
    }
    ours = {
        authority
        for authority, events in track.items()
        if events[-1]["handelse"] in {"förtydligandefråga om nämnaren"}
        or (authority, events[-1]["datum"], events[-1]["klockslag"]) in P11_SUPERSEDED
    }
    outstanding = sorted(
        authority.replace("Länsstyrelsen i ", "")
        for authority in asked
        if authority not in answered and authority not in ours
    )
    lines = ["", f"NÄMNAREN, P11 ({len(answered)} av {len(asked)} svar inne)"]
    if ours:
        for authority in sorted(ours):
            lines.append(
                f"  {authority.replace('Länsstyrelsen i ', '')}: frågar tillbaka, "
                "svaret följer tillämpningsnot 9"
            )
    if outstanding:
        first = min(asked.values())
        due = add_working_days(date.fromisoformat(first), P11_REMINDER_DAYS)
        missing = add_working_days(due, P11_SILENCE_DAYS)
        lines.append(f"  utan svar ({len(outstanding)}): {', '.join(outstanding)}")
        lines.append(
            f"  påminnelse tidigast {due.isoformat()}, saknad nämnare "
            f"{missing.isoformat()}. Frågan saknar frist enligt not 7 och "
            "skjuter inte upp publiceringen."
        )
    return lines


# P12 gives every authority three weeks on its own results, and tillämpningsnot
# 8 says that publication is any surface that makes those results readable. Day
# 40 is therefore not the floor: the floor is the day after the three weeks run
# out, counted from the day the packets went. Before the packets go, day 40 is
# the only floor there is, and the report says so.
REPLY_WEEKS = 21
# Not 8 sets a floor rather than a date. The day chosen on 7 October 2026 is the
# Monday after it, and the reasons are in docs/PUBLICERING.md.
CHOSEN_DAY = "2026-10-26"


def runbook_dates(rows: list[dict]) -> list[date]:
    """The days the publication plan fixes a mailbox pass to, in order.

    `docs/PUBLICERING.md` section 5 puts a pass on the last day of the reply
    period and another on the morning of the cut, because the weekend lies
    between them and an answer that arrives on the deadline has to be in the
    material before any surface opens. Those two days override the fourteen-day
    interval, which knows about service of process and nothing about the plan.
    """
    sent = [
        row
        for row in rows
        if row["handelse"] == "P12-paket avsänt" and row["myndighet"] != "samtliga"
    ]
    if not sent:
        return []
    dispatch = max(date.fromisoformat(row["datum"]) for row in sent)
    return [dispatch + timedelta(days=REPLY_WEEKS), date.fromisoformat(CHOSEN_DAY)]


def publication_lines(rows: list[dict], today: date) -> list[str]:
    """When the earliest surface may open, and what the packets are waiting for."""
    sent = [
        row
        for row in rows
        if row["handelse"] == "P12-paket avsänt" and row["myndighet"] != "samtliga"
    ]
    if not sent:
        floor = add_working_days(DAY_ZERO, PUBLICATION_DAY)
        return [
            f"PUBLICERING: tidigast {floor.isoformat()}, dag {PUBLICATION_DAY}, "
            "och först när P12-paketen gått och tre veckor löpt enligt not 8."
        ]

    dispatch = max(date.fromisoformat(row["datum"]) for row in sent)
    deadline = dispatch + timedelta(days=REPLY_WEEKS)
    floor = deadline + timedelta(days=1)
    answered = {
        row["myndighet"]
        for row in rows
        if row["handelse"] == "svar på P12-paket"
        and row.get("notering", "").find("Autosvar") != 0
    }
    lines = [
        "",
        f"PUBLICERING: tidigast {floor.isoformat()}, enligt tillämpningsnot 8, "
        f"vald dag {CHOSEN_DAY}. P12-paketen gick {dispatch.isoformat()} till "
        f"{len({row['myndighet'] for row in sent})} myndigheter, svarstiden går "
        f"ut {deadline.isoformat()}.",
    ]
    if today <= deadline:
        left = (deadline - today).days
        lines.append(
            f"  {left} dagar kvar av svarstiden. Substantiella svar inne: "
            f"{len(answered)}. Ett autosvar är inget svar enligt P1."
        )
    else:
        lines.append(
            f"  Svarstiden är ute. Substantiella svar inne: {len(answered)}. "
            "Ett svar som kommer efter fristen publiceras också, oavkortat."
        )
    return lines


def report(rows: list[dict], today: date) -> list[str]:
    """The report, most urgent first."""
    lines: list[str] = []
    holes = unmapped(rows)
    if holes:
        lines.append(
            f"OKÄNDA HÄNDELSETYPER, sidan går inte att avgöra: {sorted(holes)}"
        )
        lines.append("")

    tracks = by_request(rows)
    items = {key: state(events, today) for key, events in sorted(tracks.items())}
    day = working_days_between(DAY_ZERO, today)
    lines.append(
        f"Dag {day} av {PUBLICATION_DAY}. {len(tracks)} begäranden, "
        f"{sum(1 for i in items.values() if i['closed'])} avslutade enligt not 3, "
        f"{sum(1 for i in items.values() if i['partial'])} delleveranser, "
        f"{sum(1 for i in items.values() if i['fee_stopped'] and not i['closed'])} "
        f"avgiftsstoppade."
    )
    lines.extend(publication_lines(rows, today))

    lines.extend(denominator_lines(rows, today))
    lines.extend(after_close_lines(rows))

    cases = running_cases()
    interval = sweep_interval()
    if cases or interval < SWEEP_DAYS:
        swept = last_sweep(rows)
        since = (today - swept).days if swept else None
        lines.append("")
        if since is None:
            lines.append(
                f"BREVLÅDAN: ingen genomgång är loggad, och {len(cases)} mål löper. "
                "GÖR EN GENOMGÅNG OCH LOGGA DEN."
            )
        elif since > interval:
            lines.append(
                f"BREVLÅDAN: senast genomgången {swept.isoformat()}, {since} dagar "
                f"sedan, alltså över {interval}. GÖR EN GENOMGÅNG NU: en handling "
                "i ett mål är delgiven två veckor efter att domstolen skickat den, "
                "oavsett om den lästs, och P8 ger tre arbetsdagar för ett nytt beslut."
            )
        else:
            due = swept + timedelta(days=interval)
            fixed = [day for day in runbook_dates(rows) if swept < day < due]
            lines.append(
                f"BREVLÅDAN: senast genomgången {swept.isoformat()}, {since} dagar "
                f"sedan. Nästa senast {min([*fixed, due]).isoformat()}."
            )
            if fixed:
                lines.append(
                    "  Datumet kommer ur publiceringsplanen avsnitt 5 och inte ur "
                    f"intervallet på {interval} dagar: planen lägger en genomgång "
                    "på svarstidens sista dag och en på snittets morgon."
                )
        for row in sorted(cases, key=lambda r: r["malnummer"]):
            court = row.get("instans_dit_det_stalldes") or "?"
            lines.append(
                f"  mål {row['malnummer']} i {court}, {row['myndighet']} "
                f"{row['klass']}, dnr {row['diarienummer']}"
            )

    due = sorted(
        ((key, i) for key, i in items.items() if i["waiting_on"] == "dig"),
        key=lambda pair: (pair[1]["due"] or date.max, pair[0]),
    )
    lines.append("")
    lines.append(f"KRÄVER DIG ({len(due)})")
    if not due:
        lines.append("  inget")
    for (authority, klass), item in due:
        if item["due"]:
            late = (today - item["due"]).days
            when = f"frist {item['due'].isoformat()}"
            when += f", {late} dagar sen" if late > 0 else ""
        else:
            when = item["note"] or ""
        lines.append(
            f"  {authority} {klass}: {item['last_event']['handelse']} "
            f"{item['last_event']['datum']} ({item['step'] or '-'}) {when}"
        )

    waiting = [
        (key, i)
        for key, i in items.items()
        if i["waiting_on"] == "myndigheten" and not i["closed"]
    ]
    lines.append("")
    lines.append(f"VÄNTAR PÅ MYNDIGHETEN ({len(waiting)})")
    for (authority, klass), item in sorted(
        waiting, key=lambda pair: pair[1]["silent_since"]
    ):
        silence = working_days_between(item["silent_since"], today)
        quiet = "i dag" if silence == 0 else f"tyst {silence} arbetsdag"
        if silence > 1:
            quiet += "ar"
        notes = [n for n in (item["note"],) if n]
        if item["decision_pending"]:
            notes.append("begärt beslut inte meddelat, inte slutstatus enligt not 3")
        flag = f"  [{'; '.join(notes)}]" if notes else ""
        lines.append(
            f"  {authority} {klass}: {item['last_event']['handelse']} "
            f"{item['last_event']['datum']}, {quiet}{flag}"
        )

    delivered = [key for key, i in items.items() if i["closed"]]
    lines.append("")
    lines.append(f"AVSLUTADE ({len(delivered)})")
    lines.append(
        "  "
        + ", ".join(f"{a.replace('Länsstyrelsen i ', '')} {k}" for a, k in delivered)
    )

    own = [p for p in pledges() if p["status"] != "gjort"]
    dated = [p for p in own if p.get("frist")]
    open_now = [p for p in own if p["status"] == "öppet" and not p.get("frist")]
    waiting = [p for p in own if p["status"] == "väntar" and not p.get("frist")]
    lines.append("")
    lines.append(f"EGNA ÅTAGANDEN ({len(own)})")
    # A pledge with a deadline is not a pledge any more, it is a deadline, so it
    # is printed first and with the days left.
    for pledge in sorted(dated, key=lambda p: p["frist"]):
        left = (date.fromisoformat(pledge["frist"]) - today).days
        lines.append(f"  FRIST {pledge['frist']}, om {left} dagar")
        lines.append(f"      {pledge['atagande']}")
        lines.append(f"      {pledge['kalla']}")
    for pledge in sorted(open_now, key=lambda p: p["oppnat"]):
        age = (today - date.fromisoformat(pledge["oppnat"])).days
        lines.append(f"  {pledge['atagande']}")
        lines.append(
            f"      {pledge['kalla']}, öppet sedan {pledge['oppnat']}, {age} dagar"
        )
    for pledge in sorted(waiting, key=lambda p: p["oppnat"]):
        lines.append(f"  [väntar] {pledge['atagande']}")
        lines.append(f"      {pledge['kalla']}")
    return lines


def main() -> int:
    """Print the report for today."""
    rows = load()
    for line in report(rows, date.today()):
        print(line)
    return 1 if unmapped(rows) else 0


if __name__ == "__main__":
    sys.exit(main())
