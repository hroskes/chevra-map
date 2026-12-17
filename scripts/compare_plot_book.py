"""Compare the plot-book transcription to the burial list.

Run from the repository root:

    python scripts/compare_plot_book.py

Reads data/plot-book.csv, data/plot-book-boxes.csv, and data/burials.csv.
Writes data/plot-book-review.csv and web/staff.json. Does not change the
burial list, the plot grid, or the public map. An R is read as reserved and
is still to confirm. Any other mark is ink. It is not a reservation. A box
with no crop rectangle stops the script before staff.json is written.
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
BOX_CSV = ROOT / "data" / "plot-book-boxes.csv"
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


def sentences(text: str) -> list[str]:
    cleaned = re.sub(r"\s+", " ", text or "").strip()
    if not cleaned:
        return []
    return [part.strip() for part in re.split(r"(?<=[.])\s+(?=[A-Z])", cleaned) if part.strip()]


def say(*parts: str) -> str:
    return re.sub(r"\s+", " ", " ".join(part.strip() for part in parts if part and part.strip())).strip()


def boilerplate_sentence(sentence: str) -> bool:
    lowered = sentence.lower().rstrip(".")
    if re.match(r"^name\b", lowered) and re.search(r"\b(are|is) clear$", lowered):
        return True
    if lowered in {"the date is clear", "name and date are clear"}:
        return True
    if re.match(r"^(the )?lot (\d+\s+)?(counted up|lines up)\b", lowered):
        return True
    return False


def restates_book_name(sentence: str, name: str) -> bool:
    if not name or name.lower() not in sentence.lower():
        return False
    remainder = sentence.lower().replace(name.lower(), " ")
    remainder = re.sub(r"\b(the|name|reads|read|is|are|clear|book|says|a|an)\b", " ", remainder)
    return re.sub(r"[^a-z]+", "", remainder) == ""


def extra_note(entry: dict) -> str:
    name = entry.get("name_as_written") or ""
    kept = []
    for sentence in sentences(entry.get("reading_note") or ""):
        if boilerplate_sentence(sentence) or restates_book_name(sentence, name):
            continue
        kept.append(sentence)
    return " ".join(kept)


def margin_sentence(entry: dict) -> str:
    number = entry.get("margin_number") or ""
    if not number:
        return ""
    if number in (entry.get("reading_note") or ""):
        return ""
    return (
        f"A second number, {number}, is written at the right edge. "
        "It is not used as the lot."
    )


def mark_already_described(entry: dict) -> bool:
    note = (entry.get("reading_note") or "").lower()
    mark = (entry.get("mark") or "").strip().lower()
    if not note or not mark:
        return False
    parts = [part.strip() for part in re.split(r"[;,]", mark) if part.strip()]

    def hit(part: str) -> bool:
        if part in note:
            return True
        if part == "x":
            return re.search(r"\bx\b", note) is not None
        words = [
            word
            for word in re.findall(r"[a-z]+", part)
            if word not in {"to", "the", "a", "an", "of", "on", "at", "and"} and len(word) > 2
        ]
        return any(word in note for word in words)

    return bool(parts) and all(hit(part) for part in parts)


def mark_sentence(entry: dict) -> str:
    mark = (entry.get("mark") or "").strip()
    if not mark:
        return ""
    bits = []
    if not mark_already_described(entry):
        bits.append(f"Mark: {mark}.")
    note = entry.get("reading_note") or ""
    if mark_is_r(mark, note) and "still to confirm" not in note.lower():
        bits.append("An R is read as reserved. That reading is still to confirm.")
    return " ".join(bits)


def date_unsettled(note: str) -> bool:
    if re.search(r"\bread as\b.+\band as\b", note, re.I):
        return True
    for sentence in sentences(note):
        lowered = sentence.lower()
        if not re.search(r"\b(date|day|year|month)\b", lowered):
            continue
        if re.search(r"\b(not agreed|not secure|was not read|not read)\b", lowered):
            return True
    return False


def date_news(entry: dict, burial: dict | None) -> str:
    if not burial:
        return ""
    sentence = date_sentence(entry, burial)
    if sentence in {"The dates agree.", "The book has no date on this line."}:
        return ""
    return sentence


def list_date_clause(entry: dict, burial: dict | None) -> str:
    if not burial or not date_unsettled(entry.get("reading_note") or ""):
        return ""
    when = list_when(burial)
    if not when or when == "no date":
        return ""
    return f"The lists use {when}."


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
    who = display_name(burial)
    note = extra_note(entry)
    dates = date_news(entry, burial)
    mark = mark_sentence(entry)
    margin = margin_sentence(entry)
    if how == "full" and dates_conflict(parse_date(entry["date_as_written"]), list_date(burial)):
        detail = say(note, dates, mark, margin)
        return blank_review(entry, "date_diff", True, detail, burial)
    if how == "full":
        detail = say(note, dates, mark, margin) or "The plot book matches."
        return blank_review(entry, "same", bool(entry["mark"]), detail, burial)
    if how == "last_only":
        lead = ""
        if "first name" not in (entry.get("reading_note") or "").lower():
            lead = "No first name was read."
        detail = say(lead, note, f"The lists have {who}.", dates, mark, margin)
        return blank_review(entry, "surname_only", True, detail, burial)
    detail = say(
        f"The book reads {entry['name_as_written']}.",
        f"The lists have {who}.",
        note,
        dates,
        mark,
        margin,
    )
    return blank_review(entry, "name_diff", True, detail, burial)


def uncertain_detail(entry: dict, burial: dict | None, matches: list[dict]) -> str:
    parts = [entry["reading_note"] or "The reading is uncertain."]
    if burial and entry["lot_number"] and burial["lot_number"] and not same_square(entry, burial):
        parts.append(f"The lists have {display_name(burial)} at {place(burial)}.")
    elif burial:
        parts.append(list_date_clause(entry, burial))
    elif matches:
        found = "; ".join(f"{display_name(person)} at {place(person)}" for person in matches)
        parts.append(f"A similar name in the lists, not treated as the same person: {found}.")
    elif entry["name_as_written"] and entry["lot_number"]:
        parts.append("The lists have no burial on this lot.")
    parts.append(margin_sentence(entry))
    parts.append(mark_sentence(entry))
    return say(*parts)


def reviews_for(entry: dict, occupants: list[dict], by_name: dict, reservations: list[dict]) -> list[dict]:
    reservation = reservation_for(entry, reservations)
    if reservation:
        fresh = [
            sentence
            for sentence in sentences(entry["reading_note"])
            if not boilerplate_sentence(sentence) and sentence.rstrip(".") not in reservation["note"]
        ]
        lead = ""
        if "reserved" not in reservation["note"].lower():
            lead = f"{reservation['held_for']} is living and reserved this lot."
        detail = say(lead, reservation["note"], " ".join(fresh))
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
                    say(
                        entry["reading_note"] or "The book box has no name.",
                        f"The lists have {display_name(person)}, dated {list_when(person)}.",
                        mark_sentence(entry),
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
                detail = say(
                    extra_note(entry) or f"The book writes {entry['name_as_written']} and does not write a lot number.",
                    date_news(entry, person),
                    list_date_clause(entry, person),
                    mark_sentence(entry),
                )
                return [blank_review(entry, "book_unnumbered", True, detail, person)]
            detail = say(
                extra_note(entry) or f"The book writes {entry['name_as_written']} with no lot number.",
                f"The lists also have no lot for {display_name(person)}.",
                date_news(entry, person),
                mark_sentence(entry),
            )
            return [blank_review(entry, "no_lot_both", True, detail, person)]
        if len(matches) > 1:
            found = "; ".join(f"{display_name(person)} at {place(person)}" for person in matches)
            return [
                blank_review(
                    entry,
                    "ambiguous_name",
                    True,
                    f"More than one list row matches {entry['name_as_written']}: {found}.",
                )
            ]
        return [
            blank_review(
                entry,
                "book_only",
                True,
                say(
                    extra_note(entry) or f"The book writes {entry['name_as_written']}.",
                    "No list row has that first and last name.",
                ),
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
            detail = say(
                f"The lists have {display_name(person)} in this field with no lot.",
                "The map still uses the lists.",
                date_news(entry, person),
                mark_sentence(entry),
            )
            reviews.append(blank_review(entry, "book_places", True, detail, person))
        elif len(matches) == 1 and elsewhere:
            person = elsewhere[0]
            detail = say(
                "This lot is empty in the lists.",
                f"The lists have {display_name(person)} at {place(person)}.",
                "The map still uses the lists.",
                date_news(entry, person),
                mark_sentence(entry),
            )
            reviews.append(blank_review(entry, "other_field", True, detail, person))
        elif len(other_lot) == 1 and not elsewhere:
            person = other_lot[0]
            detail = say(
                f"The lists have {display_name(person)} at {place(person)}.",
                "The map still uses the lists.",
                date_news(entry, person),
            )
            reviews.append(blank_review(entry, "location_diff", True, detail, person))
        elif len(matches) > 1:
            found = "; ".join(f"{display_name(person)} at {place(person)}" for person in matches)
            reviews.append(
                blank_review(
                    entry,
                    "ambiguous_name",
                    True,
                    f"More than one list row matches {entry['name_as_written']}: {found}.",
                )
            )
        else:
            detail = say(
                extra_note(entry) or entry["name_as_written"],
                "No burial in the lists on this lot.",
                mark_sentence(entry),
                margin_sentence(entry),
            )
            reviews.append(blank_review(entry, "book_only", True, detail))

    for person in matches:
        if person["burial_id"] in occupant_ids:
            continue
        if any(review["burial_id"] == person["burial_id"] for review in reviews):
            continue
        if person["field"] != entry["field"] or not same_square(entry, person):
            detail = f"The same name also appears at {place(person)}."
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
        when = list_when(burial)
        dated = f", dated {when}" if when and when != "no date" else ""
        if burial["lot_number"]:
            detail = f"No box in the plot-book transcription matches this person{dated}."
            kind = "list_only"
        else:
            detail = f"The transcribed pages do not give this person a lot{dated}."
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


def load_clips() -> dict[str, dict]:
    clips = {}
    with BOX_CSV.open(newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            clips[row["book_id"]] = {
                "x": int(row["x"]),
                "y": int(row["y"]),
                "width": int(row["width"]),
                "height": int(row["height"]),
            }
    return clips


def clip_for(entry: dict, clips: dict[str, dict]) -> dict | None:
    if entry["entry_kind"] != "box":
        return None
    clip = clips.get(entry["book_id"])
    if clip is None:
        raise SystemExit(f"{entry['book_id']} has no crop rectangle")
    if min(clip["x"], clip["y"]) < 0 or clip["width"] < 1 or clip["height"] < 1:
        raise SystemExit(f"{entry['book_id']} has an empty crop rectangle")
    return {
        "file": entry["scan"],
        "x": clip["x"],
        "y": clip["y"],
        "width": clip["width"],
        "height": clip["height"],
    }


def staff_payload(
    entries: list[dict],
    reviews: list[dict],
    reservations: list[dict],
    occupied: set[tuple],
    clips: dict[str, dict],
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
        record = {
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
        clip = clip_for(entry, clips)
        if clip:
            record["clip"] = clip
        staff_entries.append(record)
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


def one_detail(reviews: list[dict], burial_id: str) -> str:
    found = [review["detail"] for review in reviews if review["burial_id"] == burial_id]
    if len(found) != 1:
        raise SystemExit(f"Expected one detail for {burial_id}, found {len(found)}")
    return found[0]


def check(entries: list[dict], reviews: list[dict], payload: dict) -> None:
    halpern = one_detail(reviews, "b0457")
    if "Mark on the page" in halpern or "field A, row 3, lot 6" in halpern or "Meaning not confirmed" in halpern:
        raise SystemExit(f"Halpern detail is still repetitive: {halpern}")
    if "cut at the right edge" not in halpern or "column I" not in halpern:
        raise SystemExit(f"Halpern detail lost the reading: {halpern}")
    hess = one_detail(reviews, "b0524")
    if "field A, row 3, lot 5" in hess or "The lists have Meta Hess" in hess:
        raise SystemExit(f"Hess detail repeats the list place: {hess}")
    if "The lists use 2/21/70." not in hess:
        raise SystemExit(f"Hess detail lost the list date: {hess}")
    victor = one_detail(reviews, "b0197")
    if "The dates agree" in victor or "The lists have Victor Cohen" in victor:
        raise SystemExit(f"Victor Cohen detail still restates the lists: {victor}")
    if "scribble" not in victor.lower():
        raise SystemExit(f"Victor Cohen detail lost the mark: {victor}")
    kramer = one_detail(reviews, "b0715")
    if "Albert Kramer" not in kramer or "Alfred Kramer" not in kramer:
        raise SystemExit(f"Kramer detail lost the spelling difference: {kramer}")
    if "The dates agree" in kramer or "lot 12" in kramer:
        raise SystemExit(f"Kramer detail still restates the agreement: {kramer}")
    if any("Meaning not confirmed" in review["detail"] or "Mark on the page" in review["detail"] for review in reviews):
        raise SystemExit("A review still uses the old mark sentence")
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
    boxes = [entry for entry in payload["entries"] if entry["entryKind"] == "box"]
    if len(boxes) != 156 or any("clip" not in entry for entry in boxes):
        raise SystemExit("Every plot-book box needs a crop rectangle")
    if any("clip" in entry for entry in payload["entries"] if entry["entryKind"] != "box"):
        raise SystemExit("A page note or margin entry was given a crop")
    if fox["clip"]["file"] != "field-A.jpg" or plain_x["clip"]["file"] != "field-B.jpg":
        raise SystemExit("A crop file does not match the scan column")


def main() -> None:
    entries = read_csv(BOOK_CSV)
    burials = read_csv(BURIAL_CSV)
    reservations = load_reservations()
    reviews = build(entries, burials, reservations)
    payload = staff_payload(entries, reviews, reservations, occupied_squares(burials), load_clips())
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
