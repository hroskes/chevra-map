"""Locate each plot-book box on its scan.

Reads the JPEGs in "Stanley book scans/" and data/plot-book.csv. Writes
data/plot-book-boxes.csv. Not part of the GitHub build. Re-running replaces
that file. ADJUST nudges a box after the rules are paired. A crop then grows
to take in a rule or a mark that the paired rectangle still cuts.
"""

from __future__ import annotations

import csv
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.ndimage import binary_closing

ROOT = Path(__file__).resolve().parents[1]
SCAN_DIR = ROOT / "Stanley book scans"
BOOK_CSV = ROOT / "data" / "plot-book.csv"
OUT_CSV = ROOT / "data" / "plot-book-boxes.csv"

# Extra pixels past the ruled line: left, right. Row 1 of field R keeps the
# names written in the left margin. Row 3 keeps the circled numbers on the right.
PAD = {
    ("field-A.jpg", "I"): (70, 55),
    ("field-A.jpg", "II"): (28, 48),
    ("field-A.jpg", "III"): (40, 130),
    ("field-B.jpg", "I"): (55, 48),
    ("field-B.jpg", "II"): (28, 40),
    ("field-B.jpg", "III"): (28, 36),
    ("field-R.jpg", "Row 1"): (200, 24),
    ("field-R.jpg", "Row 2"): (24, 36),
    ("field-R.jpg", "Row 3"): (24, 110),
}

# Header rules above the first grave. Dropped before the lines are paired.
SKIP_LEADING = {
    ("field-A.jpg", "II"): 1,
    ("field-B.jpg", "I"): 1,
    ("field-B.jpg", "II"): 1,
    ("field-B.jpg", "III"): 2,
    ("field-R.jpg", "Row 2"): 1,
}

# Pixels of page kept above a box's top rule, where the date is written.
DATE_PAD = {
    ("field-R.jpg", "Row 1"): 78,
}

# A name written in the gap above the next rectangle, not inside one.
# The crop is that gap. The rectangle below keeps only a small margin.
GAP_IDS = {"pb0061", "pb0079", "pb0082", "pb0098"}

# book_id -> (dx, dy, dw, dh). Morris Kahn's name sits above the first rule.
ADJUST: dict[str, tuple[int, int, int, int]] = {
    "pb0037": (0, -24, 0, 24),
}


def read_boxes() -> dict[str, list[dict]]:
    grouped: dict[str, list[dict]] = {}
    with BOOK_CSV.open(newline="", encoding="utf-8-sig") as handle:
        for row in csv.DictReader(handle):
            if row["entry_kind"] != "box":
                continue
            grouped.setdefault(row["scan"], []).append(row)
    for rows in grouped.values():
        rows.sort(key=lambda row: (row["column_label"], int(row["box_order"])))
    return grouped


def pen_mask(rgb: np.ndarray) -> np.ndarray:
    red = rgb[:, :, 0].astype(np.int16)
    green = rgb[:, :, 1].astype(np.int16)
    blue = rgb[:, :, 2].astype(np.int16)
    lum = 0.3 * red + 0.59 * green + 0.11 * blue
    return (lum < 118) & (green < red + 18)


def rule_segments(mask: np.ndarray) -> list[dict]:
    closed = binary_closing(mask, structure=np.ones((1, 15), dtype=bool))
    height, width = closed.shape
    runs = []
    for y in range(40, height - 30):
        row = closed[y]
        padded = np.concatenate(([False], row, [False]))
        diff = np.diff(padded.astype(np.int8))
        starts = np.where(diff == 1)[0]
        ends = np.where(diff == -1)[0]
        for x0, x1 in zip(starts, ends):
            if x1 - x0 >= 250:
                runs.append((y, int(x0), int(x1)))
    lines: list[dict] = []
    for y, x0, x1 in runs:
        placed = False
        for line in lines:
            if y - line["y1"] <= 6 and not (x1 < line["x0"] - 40 or x0 > line["x1"] + 40):
                line["y1"] = y
                line["x0"] = min(line["x0"], x0)
                line["x1"] = max(line["x1"], x1)
                line["n"] += 1
                placed = True
                break
        if not placed:
            lines.append({"y0": y, "y1": y, "x0": x0, "x1": x1, "n": 1})
    kept = []
    for line in lines:
        if line["n"] < 2:
            continue
        line["y"] = (line["y0"] + line["y1"]) // 2
        line["xc"] = (line["x0"] + line["x1"]) // 2
        kept.append(line)
    return kept


def column_ys(lines: list[dict]) -> list[tuple[list[dict], list[int]]]:
    """Group rules into columns, then put a rule in every column it crosses.

    A line that runs through the gutter keeps one center, so a real rule can
    miss its column. Overlap with the column's own ruled width puts it back.
    """
    groups = column_groups(lines)
    windows = []
    for group in groups:
        windows.append(
            (
                int(np.median([line["x0"] for line in group])),
                int(np.median([line["x1"] for line in group])),
            )
        )
    columns = []
    for group, (x0, x1) in zip(groups, windows):
        ys = []
        for line in lines:
            overlap = min(line["x1"], x1 + 30) - max(line["x0"], x0 - 30)
            if overlap >= 200:
                ys.append(line["y"])
        columns.append((group, ys))
    return columns


def column_groups(lines: list[dict]) -> list[list[dict]]:
    ordered = sorted(lines, key=lambda line: line["xc"])
    groups: list[list[dict]] = [[ordered[0]]]
    for line in ordered[1:]:
        if line["xc"] - groups[-1][-1]["xc"] > 140:
            groups.append([line])
        else:
            groups[-1].append(line)
    groups = [group for group in groups if len(group) >= 8]
    groups.sort(key=lambda group: np.median([line["xc"] for line in group]))
    return groups


def rule_ys(ys: list[int], height: int, skip: int) -> list[int]:
    values = sorted(set(ys))
    merged: list[int] = []
    for y in values:
        if merged and y - merged[-1] < 36:
            merged[-1] = (merged[-1] + y) // 2
        else:
            merged.append(y)
    values = [y for y in merged if 60 < y < height - 15]
    return values[skip:]


def split_wide(top: int, bottom: int) -> list[tuple[str, int, int]]:
    """A long space with a missed rule. One box-and-gap per ~170px."""
    span = bottom - top
    count = max(1, round(span / 170))
    slot = span / count
    pieces = []
    for step in range(count):
        box_top = int(top + step * slot)
        box_bottom = int(box_top + slot * 0.55)
        gap_bottom = int(top + (step + 1) * slot) if step < count - 1 else bottom
        pieces.append(("box", box_top, box_bottom))
        pieces.append(("gap", box_bottom, gap_bottom))
    return pieces


def segments(ys: list[int]) -> list[tuple[str, int, int]]:
    """Alternate a ruled box and the gap below it.

    A box is the band from one rule to the next. The gap below it holds the
    next date, and sometimes a name that was not written inside a rectangle.
    Two short bands in a row are one gap split by an extra stroke. A wide
    band is a missed rule, so it is split into a box and the gap below it.
    """
    segs: list[tuple[str, int, int]] = []
    index = 0
    expect = "box"
    while index < len(ys) - 1:
        gap = ys[index + 1] - ys[index]
        if expect == "box":
            if gap < 55 and index + 2 < len(ys) and 55 <= ys[index + 2] - ys[index] <= 180:
                segs.append(("box", ys[index], ys[index + 2]))
                index += 2
            elif gap > 180:
                segs.extend(split_wide(ys[index], ys[index + 1]))
                index += 1
                expect = "box"
                continue
            else:
                segs.append(("box", ys[index], ys[index + 1]))
                index += 1
            expect = "gap"
            continue
        if gap < 55 and index + 2 < len(ys) and ys[index + 2] - ys[index + 1] < 55:
            segs.append(("gap", ys[index], ys[index + 2]))
            index += 2
        elif gap > 180:
            mid = (ys[index] + ys[index + 1]) // 2
            segs.append(("gap", ys[index], mid))
            index += 1
            expect = "box"
            # The line we have not consumed is the top of the next box.
            # Rewind onto it by leaving index where it is.
            continue
        else:
            segs.append(("gap", ys[index], ys[index + 1]))
            index += 1
        expect = "box"
    return segs


def _row_ink(lum: np.ndarray, y: int, x0: int, x1: int) -> int:
    height, width = lum.shape
    if y < 0 or y >= height or x1 <= x0:
        return 0
    return int((lum[y, x0:x1] < 140).sum())


def loosen(lum: np.ndarray, boxes: list[dict], previous: list[dict], right_limit: int) -> None:
    """Grow a crop so a cut rule or a mark beside the box stays inside it.

    The paired rectangle often ends in the middle of a thick rule, and a name
    written against the rule above can start above the crop. A first name can
    also run out the left side. The growth stops at that ink. It does not
    climb into the grave above, and it does not cross into the next column.
    """
    height, width = lum.shape
    original = [(box["y"], box["y"] + box["height"]) for box in boxes]
    for index, box in enumerate(boxes):
        x = box["x"]
        y = box["y"]
        w = box["width"]
        h = box["height"]
        x0 = min(width - 1, x + 36)
        x1 = max(x0 + 1, min(width, x + w - 36))
        span = max(1, x1 - x0)
        rule_level = max(280, int(span * 0.62))

        def ink(row: int) -> int:
            return _row_ink(lum, row, x0, x1)

        starts_on_rule = any(ink(row) > rule_level for row in range(y, min(height, y + 6)))
        head = [ink(row) for row in range(y, min(height, y + 12))]
        # A dark band that fades out is the grave above, not this name.
        fading_above = len(head) == 12 and head[0] > 80 and min(head[8:]) < 40
        if not starts_on_rule and not fading_above:
            # A rule counts only when the handwriting runs up to it. A blank
            # band means this crop already clears the grave above.
            row = y - 1
            limit = max(-1, y - 28)
            blank_run = 0
            found_rule = False
            while row > limit:
                count = ink(row)
                if count > rule_level:
                    found_rule = True
                    break
                if count < 32:
                    blank_run += 1
                    if blank_run >= 8:
                        break
                else:
                    blank_run = 0
                row -= 1
            if found_rule:
                while row > limit and ink(row) > rule_level:
                    row -= 1
                new_y = max(0, row - 8)
                if index:
                    new_y = max(new_y, original[index - 1][1] - 22)
                if new_y < y:
                    h += y - new_y
                    y = new_y

        bottom = y + h
        next_top = original[index + 1][0] if index + 1 < len(boxes) else None
        limit_row = min(height, bottom + 16)
        if next_top is not None:
            limit_row = min(limit_row, next_top + 4)
        extra = 0
        while bottom + extra < limit_row and ink(bottom + extra) > 40:
            extra += 1
        margin = 0
        while extra and margin < 8 and bottom + extra + margin < limit_row:
            if ink(bottom + extra + margin) > 40:
                break
            margin += 1
        h += extra + margin

        def column_ink(col: int) -> int:
            if col < 0 or col >= width or h <= 12:
                return 0
            band = lum[y + 4 : y + h - 4, col]
            return int((band < 140).sum())

        reach = 0
        room = max(0, right_limit - (x + w))
        # A neighbor column is close. Keep a short gutter mark, not the next grave.
        cap = min(room, 88 if right_limit >= width - 2 else 36)
        while reach < cap and column_ink(x + w + reach) > 4:
            reach += 1
        pad = 0
        while reach and pad < 12 and reach + pad < cap and column_ink(x + w + reach + pad) <= 4:
            pad += 1
        w += reach + pad

        # A first name written out the left side. A column that is dark for
        # most of the box is the page shadow, not a letter, so it is left out.
        y0 = min(height - 1, y + 8)
        y1 = max(y0 + 1, min(height, y + h - 8))
        band = max(1, y1 - y0)
        solid = int(band * 0.7)

        def left_dark(col: int) -> int:
            if col < 0 or col >= width:
                return 0
            return int((lum[y0:y1, col] < 140).sum())

        overlapped = [
            prev["x"] + prev["width"]
            for prev in previous
            if prev["y"] < y + h and prev["y"] + prev["height"] > y
        ]
        left_limit = max(overlapped) if overlapped else 0
        room = max(0, x - left_limit - 8)
        cap = min(64, room)
        reach = 0
        solid_run = 0
        while reach < cap:
            dark = left_dark(x - 1 - reach)
            if dark <= 5:
                break
            if dark >= solid:
                solid_run += 1
                if solid_run > 16:
                    reach = max(0, reach - (solid_run - 1))
                    break
            else:
                solid_run = 0
            reach += 1
        pad = 0
        while reach and pad < 14 and reach + pad < cap and left_dark(x - 1 - reach - pad) <= 5:
            pad += 1
        x -= reach + pad
        w += reach + pad

        box["x"] = max(0, x)
        box["y"] = y
        box["width"] = max(20, w)
        box["height"] = max(20, h)


def measure_page(scan: str, rows: list[dict], rgb: np.ndarray) -> list[dict]:
    by_column: dict[str, list[dict]] = {}
    for row in rows:
        by_column.setdefault(row["column_label"], []).append(row)
    labels = []
    for row in rows:
        if row["column_label"] not in labels:
            labels.append(row["column_label"])
    columns = column_ys(rule_segments(pen_mask(rgb)))
    if len(columns) != len(labels):
        raise SystemExit(f"{scan}: found {len(columns)} columns, wanted {labels}")
    height, width = rgb.shape[:2]
    found = []
    for label, (group, raw_ys) in zip(labels, columns):
        column_rows = by_column[label]
        skip = SKIP_LEADING.get((scan, label), 0)
        ys = rule_ys(raw_ys, height, skip)
        segs = segments(ys)
        boxes = [(top, bottom) for kind, top, bottom in segs if kind == "box"]
        gaps = [(top, bottom) for kind, top, bottom in segs if kind == "gap"]
        needed = sum(1 for row in column_rows if row["book_id"] not in GAP_IDS)
        print(
            f"{scan} {label}: {len(group)} rules, {len(boxes)} boxes, "
            f"{len(gaps)} gaps, need {needed}"
        )
        if len(boxes) + 1 == needed and boxes:
            # A last name written under the final rule, with no line below it.
            top = boxes[-1][1]
            boxes.append((top, min(height - 4, top + 92)))
        if len(boxes) > needed:
            boxes = boxes[:needed]
        if len(boxes) < needed:
            raise SystemExit(f"{scan} {label}: not enough ruled boxes")
        pad_left, pad_right = PAD[(scan, label)]
        above_normal = DATE_PAD.get((scan, label), 68)
        left = max(0, int(np.median([line["x0"] for line in group])) - pad_left)
        right = min(width, int(np.median([line["x1"] for line in group])) + pad_right)
        rect_i = 0
        assigned = []
        column_boxes = []
        for row in column_rows:
            if row["book_id"] in GAP_IDS:
                if rect_i == 0 or rect_i - 1 >= len(gaps):
                    raise SystemExit(f"{row['book_id']}: no gap above the next box")
                top, bottom = gaps[rect_i - 1]
                above = 6
            else:
                top, bottom = boxes[rect_i]
                previous = column_rows[len(assigned) - 1]["book_id"] if assigned else ""
                follows_rule = rect_i > 0 and top == boxes[rect_i - 1][1]
                above = 8 if previous in GAP_IDS or follows_rule else above_normal
                rect_i += 1
            assigned.append((row, top, bottom, above))
        for row, top, bottom, above in assigned:
            y = max(0, top - above)
            lower = min(height - 1, bottom + 6)
            box = {
                "book_id": row["book_id"],
                "x": left,
                "y": y,
                "width": max(20, right - left),
                "height": max(20, lower - y),
            }
            dx, dy, dw, dh = ADJUST.get(row["book_id"], (0, 0, 0, 0))
            box["x"] = max(0, min(width - 20, box["x"] + dx))
            box["y"] = max(0, min(height - 20, box["y"] + dy))
            box["width"] = max(20, min(width - box["x"], box["width"] + dw))
            box["height"] = max(20, min(height - box["y"], box["height"] + dh))
            column_boxes.append(box)
        found.append(column_boxes)
    lum = rgb.mean(axis=2)
    loosened = []
    previous: list[dict] = []
    for index, column_boxes in enumerate(found):
        if index + 1 < len(found) and found[index + 1]:
            right_limit = found[index + 1][0]["x"]
        else:
            right_limit = width
        loosen(lum, column_boxes, previous, right_limit)
        previous = column_boxes
        loosened.extend(column_boxes)
    return loosened


def write_csv(rows: list[dict]) -> None:
    rows = sorted(rows, key=lambda row: row["book_id"])
    with OUT_CSV.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=["book_id", "x", "y", "width", "height"])
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    grouped = read_boxes()
    all_rows: list[dict] = []
    for scan, rows in grouped.items():
        image = Image.open(SCAN_DIR / scan).convert("RGB")
        all_rows.extend(measure_page(scan, rows, np.asarray(image)))
    write_csv(all_rows)
    print(f"{len(all_rows)} boxes -> {OUT_CSV}")


if __name__ == "__main__":
    main()
