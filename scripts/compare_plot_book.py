"""Compare the plot-book transcription to the burial list.

Run from the repository root:

    python scripts/compare_plot_book.py

Reads data/plot-book.csv and data/burials.csv. Writes data/plot-book-review.csv
and web/staff.json. Does not change the burial list, the plot grid, or the
public map. An R is read as reserved and is still to confirm. Any other
mark is ink. It is not a reservation.
"""

from __future__ import annotations

import csv
import json
import re
from collections import defaultdict
from pathlib import Path

from plot_book_marks import RESERVED_R_SQUARES, mark_is_r

ROOT = Path(__file__).resolve().parents[1]
BOOK_CSV = ROOT / "data" / "plot-book.csv"
BURIAL_CSV = ROOT / "data" / "burials.csv"
RESERVATIONS = ROOT / "data" / "reservations.csv"
REVIEW_CSV = ROOT / "data" / "plot-book-review.csv"
STAFF_JSON = ROOT / "web" / "staff.json"

REVIEW_FIELDS = [
    "review_id",
    "book_id",
    "field",
    "row",
    "lot_number",
    "lot_suffix",
    "lot_basis",
    "kind",
    "follow_up",
    "book_name",
    "book_date",
    "book_reading",
    "book_mark",
    "burial_id",
    "list_name",
    "list_date",
    "list_place",
    "detail",
]

MONTHS = {
    "jan": 1,
    "january": 1,
    "feb": 2,
    "february": 2,
    "mar": 3,
    "march": 3,
    "apr": 4,
    "april": 4,
    "may": 5,
    "jun": 6,
    "june": 6,
    "jul": 7,
    "july": 7,
    "aug": 8,
    "august": 8,
    "sep": 9,
    "sept": 9,
    "september": 9,
    "oct": 10,
    "october": 10,
    "nov": 11,
    "november": 11,
    "dec": 12,
    "december": 12,
}
TITLES = {"dr", "mrs", "mr", "miss", "ms"}
ALIASES = {"wm": "william"}
RESERVED_WORDS = re.compile(r"\b(reserved|reservation|held for|hold for)\b", re.I)
BOOK_FIELDS = {"A", "B", "R"}


def read_csv(path: Path) -> list[dict]:
    with path.open(newline="", encoding="utf-8-sig") as handle:
        return list(csv.DictReader(handle))


def write_csv(path: Path, fields: list[str], rows: list[dict]) -> None:
    with path.open("w", newline="", encoding="utf-8-sig") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


def expand_year(year: int) -> int:
    if year >= 100:
        return year
    if year <= 26:
        return 2000 + year
    return 1900 + year


def parse_date(text: str) -> dict | None:
    if not text:
        return None
    cleaned = re.sub(r"\s+", " ", text.strip().replace(",", " "))
    if "?" in cleaned or re.search(r"\bor\b", cleaned, re.I):
        return None
    numeric = re.fullmatch(r"(\d{1,2})/(\d{1,2})/(\d{2,4})", cleaned)
    if numeric:
        return date_parts(int(numeric[1]), int(numeric[2]), expand_year(int(numeric[3])))
    month_day = re.fullmatch(r"(\d{1,2})/(\d{1,2})", cleaned)
    if month_day:
        return date_parts(int(month_day[1]), int(month_day[2]), None)
    named = re.fullmatch(r"([A-Za-z]+)\s+(\d{1,2})\s+(\d{2,4})", cleaned)
    if named and named[1].lower() in MONTHS:
        return date_parts(MONTHS[named[1].lower()], int(named[2]), expand_year(int(named[3])))
    month_year = re.fullmatch(r"([A-Za-z]+)\s+(\d{2,4})", cleaned)
    if month_year and month_year[1].lower() in MONTHS:
        return date_parts(MONTHS[month_year[1].lower()], None, expand_year(int(month_year[2])))
    year_only = re.fullmatch(r"(\d{2,4})", cleaned)
    if year_only:
        return date_parts(None, None, expand_year(int(year_only[1])))
    return None


def date_parts(month: int | None, day: int | None, year: int | None) -> dict:
    return {"month": month, "day": day, "year": year}


def list_date(burial: dict) -> dict | None:
    if burial["date_iso"]:
        year, month, day = (int(part) for part in burial["date_iso"].split("-"))
        return date_parts(month, day, year)
    parsed = parse_date(burial["date_raw"])
    if burial["date_year"]:
        year = int(burial["date_year"])
        if parsed is None:
            return date_parts(None, None, year)
        if parsed["year"] is None:
            parsed["year"] = year
        return parsed
    return parsed


def complete(value: dict | None) -> bool:
    return bool(value and value["year"] and value["month"] and value["day"])


def dates_conflict(book: dict | None, listed: dict | None) -> bool:
    if not book or not listed:
        return False
    for key in ("year", "month", "day"):
        if book[key] and listed[key] and book[key] != listed[key]:
            return True
    return False


def tokens(text: str) -> list[str]:
    words = re.sub(r"[^A-Za-z\s]", " ", text or "").lower().split()
    kept = []
    for word in words:
        if word in TITLES:
            continue
        kept.append(ALIASES.get(word, word))
    return kept


def book_name_parts(text: str) -> tuple[str, list[str]]:
    parts = tokens(text)
    if not parts:
        return "", []
    return parts[-1], parts[:-1]


def display_name(burial: dict) -> str:
    pieces = [burial["name_first"], burial["name_other"], burial["name_last"]]
    name = " ".join(piece for piece in pieces if piece)
    return name or burial["name_raw"]


def place(burial: dict) -> str:
    bits = []
    if burial["field"]:
        bits.append(f"field {burial['field']}")
    if burial["row"]:
        bits.append(f"row {burial['row']}")
    if burial["lot_raw"]:
        bits.append(f"lot {burial['lot_raw']}")
    if not bits:
        return "no location in the lists"
    if not burial["lot_number"]:
        return ", ".join(bits) + ", no lot"
    return ", ".join(bits)


def list_when(burial: dict) -> str:
    return burial["date_raw"] or burial["date_iso"] or "no date"


def book_where(entry: dict) -> str:
    if not entry["lot_number"]:
        if entry["entry_kind"] == "margin":
            return "not in a numbered box"
        return "no lot number written"
    lot = f"{entry['lot_number']}{entry['lot_suffix']}"
    where = f"field {entry['field']}, row {entry['row']}, lot {lot}"
    if entry["lot_basis"] == "inferred":
        return where + " (lot inferred)"
    if entry["lot_basis"] == "written":
        return where + " (lot written)"
    return where


def same_square(entry: dict, burial: dict) -> bool:
    return (
        entry["field"] == burial["field"]
        and entry["row"] == burial["row"]
        and entry["lot_number"] == burial["lot_number"]
        and (entry["lot_suffix"] or "") == (burial["lot_suffix"] or "")
    )


def agreement(entry: dict, burial: dict) -> str:
    last, firsts = book_name_parts(entry["name_as_written"])
    if not last:
        return "empty"
    listed_last = tokens(burial["name_last"])
    listed_first = tokens(burial["name_first"])
    if not listed_last or last != listed_last[-1]:
        return "last_diff"
    if not firsts:
        return "last_only"
    if not listed_first or firsts[0] != listed_first[0]:
        return "first_diff"
    return "full"


def date_sentence(entry: dict, burial: dict) -> str:
    book = parse_date(entry["date_as_written"])
    listed = list_date(burial)
    if not entry["date_as_written"]:
        return "The book has no date on this line."
    if entry["reading"] != "clear":
        return (
            f"The book date reads {entry['date_as_written']} and the reading is uncertain. "
            f"The lists have {list_when(burial)}."
        )
    if dates_conflict(book, listed):
        return f"The book date is {entry['date_as_written']}. The lists have {list_when(burial)}."
    if complete(book) and not complete(listed):
        return (
            f"The book date {entry['date_as_written']} fills in the lists' partial date "
            f"{list_when(burial)}. The lists themselves are unchanged."
        )
    if book and listed:
        return "The dates agree."
    return f"The book date reads {entry['date_as_written']}. The lists have {list_when(burial)}."


def margin_sentence(entry: dict) -> str:
    if not entry["margin_number"]:
        return ""
    return (
        f" A second number, {entry['margin_number']}, is written at the right edge. "
        "It is not used as the lot."
    )


def mark_sentence(entry: dict) -> str:
    if not entry["mark"]:
        return ""
    if mark_is_r(entry["mark"], entry["reading_note"]):
        return (
            f" Mark on the page: {entry['mark']}. "
            "An R is read as reserved. That reading is still to confirm."
        )
    return f" Mark on the page: {entry['mark']}. Meaning not confirmed."


def load_reservations() -> list[dict]:
    if not RESERVATIONS.exists():
        return []
    return read_csv(RESERVATIONS)


def reservation_for(entry: dict, reservations: list[dict]) -> dict | None:
    if entry.get("entry_kind") != "box" or not entry.get("lot_number"):
        return None
    for reservation in reservations:
        if (
            reservation["field"] == entry["field"]
            and reservation["row"] == entry["row"]
            and reservation["lot_number"] == entry["lot_number"]
            and (reservation.get("lot_suffix") or "") == (entry.get("lot_suffix") or "")
        ):
            return reservation
    return None


def is_reserved(entry: dict) -> bool:
    if entry["reading"] != "clear":
        return False
    text = " ".join(entry[key] for key in ("name_as_written", "reading_note", "mark", "struck"))
    return bool(RESERVED_WORDS.search(text))


def blank_review(entry: dict, kind: str, follow: bool, detail: str, burial: dict | None = None) -> dict:
    return {
        "book_id": entry.get("book_id", ""),
        "field": entry.get("field", ""),
        "row": entry.get("row", ""),
        "lot_number": entry.get("lot_number", ""),
        "lot_suffix": entry.get("lot_suffix", ""),
        "lot_basis": entry.get("lot_basis", ""),
        "kind": kind,
        "follow_up": "yes" if follow else "no",
        "book_name": entry.get("name_as_written", ""),
        "book_date": entry.get("date_as_written", ""),
        "book_reading": entry.get("reading", ""),
        "book_mark": entry.get("mark", ""),
        "burial_id": burial["burial_id"] if burial else "",
        "list_name": display_name(burial) if burial else "",
        "list_date": list_when(burial) if burial else "",
        "list_place": place(burial) if burial else "",
        "detail": re.sub(r"\s+", " ", detail).strip(),
    }


def full_name_matches(entry: dict, by_name: dict) -> list[dict]:
    last, firsts = book_name_parts(entry["name_as_written"])
    if not last or not firsts:
        return []
    return list(by_name.get((last, firsts[0]), []))


def compare_clear_pair(entry: dict, burial: dict) -> dict:
    how = agreement(entry, burial)
    book = parse_date(entry["date_as_written"])
    listed = list_date(burial)
    conflict = dates_conflict(book, listed)
    who = display_name(burial)
    where = place(burial)
    lead = f"The book reads {entry['name_as_written'] or 'an empty box'} at {book_where(entry)}."
    extra = margin_sentence(entry) + mark_sentence(entry)
    if how == "full" and conflict:
        detail = (
            f"{lead} The lists have {who} at {where}. {date_sentence(entry, burial)}{extra}"
        )
        return blank_review(entry, "date_diff", True, detail, burial)
    if how == "full":
        detail = f"{lead} The lists have {who} at {where}. {date_sentence(entry, burial)}{extra}"
        return blank_review(entry, "same", bool(entry["mark"]), detail, burial)
    if how == "last_only":
        detail = (
            f"{lead} No first name was read. The lists have {who} at {where}. "
            f"{date_sentence(entry, burial)}{extra}"
        )
        return blank_review(entry, "surname_only", True, detail, burial)
    detail = (
        f"{lead} The lists have {who} at {where}. The names are not the same spelling. "
        f"{date_sentence(entry, burial)}{extra}"
    )
    return blank_review(entry, "name_diff", True, detail, burial)


def uncertain_detail(entry: dict, burial: dict | None, matches: list[dict]) -> str:
    lead = entry["reading_note"] or "The reading is uncertain."
    if burial:
        lead += f" The lists have {display_name(burial)} at {place(burial)}, dated {list_when(burial)}."
    elif matches:
        found = "; ".join(f"{display_name(person)} at {place(person)}" for person in matches)
        lead += f" A similar name in the lists, not treated as the same person: {found}."
    elif entry["name_as_written"] and entry["lot_number"]:
        lead += " The lists have no burial on this lot."
    lead += margin_sentence(entry)
    lead += mark_sentence(entry)
    return lead


def reviews_for(entry: dict, occupants: list[dict], by_name: dict, reservations: list[dict]) -> list[dict]:
    reservation = reservation_for(entry, reservations)
    if reservation:
        detail = (
            f"{reservation['held_for']} is living and reserved this lot. {reservation['note']} "
            f"The plot book writes {entry['name_as_written'] or 'a name'} at {book_where(entry)}. "
            f"{entry['reading_note']} The lists have no burial on this lot. "
            "The public map marks the square reserved and does not print the name."
        )
        return [blank_review(entry, "reserved", False, detail)]

    if entry["entry_kind"] == "page_note":
        follow = entry["reading"] != "clear"
        return [blank_review(entry, "page_note", follow, entry["reading_note"])]

    matches = full_name_matches(entry, by_name)
    named = bool(entry["name_as_written"])
    on_lot = bool(entry["lot_number"])

    if entry["reading"] != "clear":
        if occupants:
            return [
                blank_review(entry, "uncertain", True, uncertain_detail(entry, person, matches), person)
                for person in occupants
            ]
        linked = matches if len(matches) == 1 else []
        person = linked[0] if linked else None
        return [blank_review(entry, "uncertain", True, uncertain_detail(entry, person, matches if not person else []), person)]

    if not named:
        if occupants:
            return [
                blank_review(
                    entry,
                    "book_empty",
                    True,
                    (
                        f"The book box at {book_where(entry)} has no name. "
                        f"The lists have {display_name(person)} there, dated {list_when(person)}."
                        f"{mark_sentence(entry)}"
                    ),
                    person,
                )
                for person in occupants
            ]
        if entry["mark"] or entry["struck"]:
            return [blank_review(entry, "mark", True, entry["reading_note"] or "Empty box with a mark.")]
        return []

    if not on_lot:
        if len(matches) == 1:
            person = matches[0]
            if person["lot_number"]:
                detail = (
                    f"The book writes {entry['name_as_written']}"
                    f"{', dated ' + entry['date_as_written'] if entry['date_as_written'] else ''}, "
                    f"and does not write a lot number. {entry['reading_note']} "
                    f"The lists have {display_name(person)} at {place(person)}, dated {list_when(person)}."
                )
                return [blank_review(entry, "book_unnumbered", True, detail, person)]
            detail = (
                f"The book writes {entry['name_as_written']} with no lot number. {entry['reading_note']} "
                f"The lists also have no lot for {display_name(person)} ({place(person)}, {list_when(person)}). "
                f"{date_sentence(entry, person)}{mark_sentence(entry)}"
            )
            return [blank_review(entry, "no_lot_both", True, detail, person)]
        if len(matches) > 1:
            found = "; ".join(f"{display_name(person)} at {place(person)}" for person in matches)
            return [
                blank_review(
                    entry,
                    "ambiguous_name",
                    True,
                    f"The book writes {entry['name_as_written']} with no lot number. More than one list row matches: {found}.",
                )
            ]
        return [
            blank_review(
                entry,
                "book_only",
                True,
                f"The book writes {entry['name_as_written']} at {book_where(entry)}. No list row has that first and last name.",
            )
        ]

    reviews = []
    occupant_ids = {person["burial_id"] for person in occupants}
    if occupants:
        reviews.extend(compare_clear_pair(entry, person) for person in occupants)
    else:
        unlotted = [person for person in matches if person["field"] == entry["field"] and not person["lot_number"]]
        elsewhere = [person for person in matches if person["field"] != entry["field"]]
        other_lot = [
            person
            for person in matches
            if person["field"] == entry["field"] and person["lot_number"] and not same_square(entry, person)
        ]
        if len(unlotted) == 1 and not elsewhere and not other_lot:
            person = unlotted[0]
            detail = (
                f"The book writes {entry['name_as_written']} at {book_where(entry)}"
                f"{', dated ' + entry['date_as_written'] if entry['date_as_written'] else ''}. "
                f"The lists have {display_name(person)} at {place(person)}, dated {list_when(person)}. "
                f"The map still uses the lists.{mark_sentence(entry)}"
            )
            reviews.append(blank_review(entry, "book_places", True, detail, person))
        elif len(matches) == 1 and elsewhere:
            person = elsewhere[0]
            detail = (
                f"The book writes {entry['name_as_written']} at {book_where(entry)}"
                f"{', dated ' + entry['date_as_written'] if entry['date_as_written'] else ''}. "
                f"That lot is empty in the lists. The lists have {display_name(person)} at {place(person)}, "
                f"dated {list_when(person)}. The map still uses the lists.{mark_sentence(entry)}"
            )
            reviews.append(blank_review(entry, "other_field", True, detail, person))
        elif len(other_lot) == 1 and not elsewhere:
            person = other_lot[0]
            detail = (
                f"The book writes {entry['name_as_written']} at {book_where(entry)}. "
                f"The lists have {display_name(person)} at {place(person)}. The map still uses the lists."
            )
            reviews.append(blank_review(entry, "location_diff", True, detail, person))
        elif len(matches) > 1:
            found = "; ".join(f"{display_name(person)} at {place(person)}" for person in matches)
            reviews.append(
                blank_review(
                    entry,
                    "ambiguous_name",
                    True,
                    f"The book writes {entry['name_as_written']} at {book_where(entry)}. More than one list row matches: {found}.",
                )
            )
        else:
            detail = (
                f"The book writes {entry['name_as_written']} at {book_where(entry)}"
                f"{', dated ' + entry['date_as_written'] if entry['date_as_written'] else ''}. "
                f"The lists have no burial on that lot.{mark_sentence(entry)}"
            )
            reviews.append(blank_review(entry, "book_only", True, detail))

    for person in matches:
        if person["burial_id"] in occupant_ids:
            continue
        if any(review["burial_id"] == person["burial_id"] for review in reviews):
            continue
        if person["field"] != entry["field"] or not same_square(entry, person):
            detail = (
                f"The same first and last name also appears in the lists as {display_name(person)} "
                f"at {place(person)}. The book line stays on {book_where(entry)}."
            )
            kind = "other_field" if person["field"] != entry["field"] else "location_diff"
            reviews.append(blank_review(entry, kind, True, detail, person))
    return reviews


def list_gaps(burials: list[dict], linked: set[str]) -> list[dict]:
    gaps = []
    for burial in burials:
        if burial["cemetery"] != "chevra" or burial["field"] not in BOOK_FIELDS:
            continue
        if burial["burial_id"] in linked:
            continue
        if burial["lot_number"]:
            detail = (
                f"The lists have {display_name(burial)} at {place(burial)}, dated {list_when(burial)}. "
                "No box in the plot-book transcription matches this person."
            )
            kind = "list_only"
        else:
            detail = (
                f"The lists have {display_name(burial)} at {place(burial)}, dated {list_when(burial)}. "
                "The transcribed pages do not clearly give this person a lot."
            )
            kind = "list_unplaced"
        gaps.append(
            blank_review(
                {
                    "book_id": "",
                    "field": burial["field"],
                    "row": burial["row"],
                    "lot_number": burial["lot_number"],
                    "lot_suffix": burial["lot_suffix"],
                    "lot_basis": "",
                    "name_as_written": "",
                    "date_as_written": "",
                    "reading": "",
                    "mark": "",
                },
                kind,
                True,
                detail,
                burial,
            )
        )
    return gaps


def build(entries: list[dict], burials: list[dict], reservations: list[dict]) -> list[dict]:
    by_square = defaultdict(list)
    by_name = defaultdict(list)
    for burial in burials:
        if burial["cemetery"] != "chevra":
            continue
        last = tokens(burial["name_last"])
        first = tokens(burial["name_first"])
        if last and first:
            by_name[(last[-1], first[0])].append(burial)
        if burial["field"] and burial["row"] and burial["lot_number"]:
            key = (burial["field"], burial["row"], burial["lot_number"], burial["lot_suffix"])
            by_square[key].append(burial)

    reviews = []
    for entry in entries:
        key = (entry["field"], entry["row"], entry["lot_number"], entry["lot_suffix"])
        occupants = by_square.get(key, []) if entry["lot_number"] else []
        reviews.extend(reviews_for(entry, occupants, by_name, reservations))

    linked = {review["burial_id"] for review in reviews if review["burial_id"]}
    reviews.extend(list_gaps(burials, linked))
    for index, review in enumerate(reviews, start=1):
        review["review_id"] = f"r{index:04d}"
    return reviews


def occupied_squares(burials: list[dict]) -> set[tuple]:
    keys = set()
    for burial in burials:
        if burial["cemetery"] != "chevra" or burial["on_map"] != "yes" or not burial["lot_number"]:
            continue
        keys.add((burial["field"], burial["row"], burial["lot_number"], burial["lot_suffix"]))
    return keys


def staff_payload(
    entries: list[dict],
    reviews: list[dict],
    reservations: list[dict],
    occupied: set[tuple],
) -> dict:
    by_book = defaultdict(list)
    for review in reviews:
        if review["book_id"]:
            by_book[review["book_id"]].append(review["review_id"])
    staff_entries = []
    reserved = 0
    for entry in entries:
        reservation = reservation_for(entry, reservations)
        square = (entry["field"], entry["row"], entry["lot_number"], entry["lot_suffix"])
        assumed = (
            entry["entry_kind"] == "box"
            and bool(entry["lot_number"])
            and mark_is_r(entry["mark"], entry["reading_note"])
            and square not in occupied
        )
        held = reservation is not None or assumed or is_reserved(entry)
        reserved += int(held)
        staff_entries.append(
            {
                "id": entry["book_id"],
                "field": entry["field"],
                "row": entry["row"],
                "lot": entry["lot_number"],
                "suffix": entry["lot_suffix"],
                "lotBasis": entry["lot_basis"],
                "column": entry["column_label"],
                "entryKind": entry["entry_kind"],
                "name": entry["name_as_written"],
                "date": entry["date_as_written"],
                "struck": entry["struck"],
                "mark": entry["mark"],
                "marginNumber": entry["margin_number"],
                "reading": entry["reading"],
                "note": entry["reading_note"],
                "markIsR": mark_is_r(entry["mark"], entry["reading_note"]),
                "reserved": held,
                "heldFor": reservation["held_for"] if reservation else "",
                "reservationNote": reservation["note"] if reservation else "",
                "reviewIds": by_book.get(entry["book_id"], []),
            }
        )
    followups = [review["review_id"] for review in reviews if review["follow_up"] == "yes"]
    return {
        "notice": (
            "Plot-book notes for fields A, B, and R. An R is read as reserved "
            "and is still to confirm. Any other mark is shown on its square "
            "in this view, or listed under the field when the box has no lot "
            "number. It is not a reservation. A named hold is marked on the "
            "public map without the person's name. The name is in these notes."
        ),
        "reservedCount": reserved,
        "entries": staff_entries,
        "reviews": reviews,
        "followups": followups,
    }


def expect(reviews: list[dict], burial_id: str, kind: str) -> None:
    found = [review for review in reviews if review["burial_id"] == burial_id and review["kind"] == kind]
    if not found:
        kinds = sorted({review["kind"] for review in reviews if review["burial_id"] == burial_id})
        raise SystemExit(f"Expected {kind} for {burial_id}, found {kinds or 'no review'}")


def check(entries: list[dict], reviews: list[dict], payload: dict) -> None:
    expect(reviews, "b0715", "name_diff")
    expect(reviews, "b1433", "other_field")
    expect(reviews, "b0937", "book_places")
    expect(reviews, "b1078", "uncertain")
    expect(reviews, "b0933", "book_unnumbered")
    expect(reviews, "b0187", "uncertain")
    expect(reviews, "b1014", "same")
    expect(reviews, "b1569", "name_diff")
    expect(reviews, "b1248", "same")
    expect(reviews, "b0305", "list_unplaced")
    ester = [
        review
        for review in reviews
        if review["book_name"] == "Ester Fox" and review["kind"] == "book_only"
    ]
    if not ester:
        raise SystemExit("Expected Ester Fox as a book-only name")
    helene = [
        review
        for review in reviews
        if review["book_name"] == "Helene" and review["kind"] == "uncertain" and not review["burial_id"]
    ]
    if not helene:
        raise SystemExit("Expected the unread Helene margin note to stay unmatched")
    if any(is_reserved(entry) for entry in entries):
        raise SystemExit("The word reserved in the plot book was treated as a reservation")
    held = [entry for entry in payload["entries"] if entry["reserved"]]
    held_keys = {(entry["field"], entry["row"], entry["lot"], entry["suffix"]) for entry in held}
    if held_keys != set(RESERVED_R_SQUARES):
        raise SystemExit(f"Reserved squares changed: {sorted(held_keys)}")
    named = [entry for entry in held if entry["heldFor"]]
    if (
        len(named) != 1
        or named[0]["heldFor"] != "Stan Junker"
        or named[0]["field"] != "R"
        or named[0]["row"] != "3"
        or named[0]["lot"] != "9"
    ):
        raise SystemExit(f"Expected Stan Junker on R row 3 lot 9, found {named}")
    by_id = {entry["id"]: entry for entry in payload["entries"]}
    circled_x = by_id["pb0016"]
    plain_x = by_id["pb0057"]
    fox = by_id["pb0036"]
    if circled_x["markIsR"] or "X" not in circled_x["mark"] or not circled_x["suffix"]:
        raise SystemExit("The field A lot 5A circled X should stay an unexplained mark")
    if plain_x["markIsR"] or plain_x["mark"] != "X" or plain_x["lot"]:
        raise SystemExit("The field B X box should stay an unexplained mark with no lot")
    if not fox["markIsR"]:
        raise SystemExit("Ester Fox's circled letter should stay an R")


def main() -> None:
    entries = read_csv(BOOK_CSV)
    burials = read_csv(BURIAL_CSV)
    reservations = load_reservations()
    reviews = build(entries, burials, reservations)
    payload = staff_payload(entries, reviews, reservations, occupied_squares(burials))
    check(entries, reviews, payload)
    write_csv(REVIEW_CSV, REVIEW_FIELDS, reviews)
    STAFF_JSON.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    kinds = defaultdict(int)
    for review in reviews:
        kinds[review["kind"]] += 1
    print(f"{len(entries)} book rows, {len(reviews)} reviews, {len(payload['followups'])} follow-ups")
    for kind in sorted(kinds):
        print(f"  {kind}: {kinds[kind]}")


if __name__ == "__main__":
    main()
