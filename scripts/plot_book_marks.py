"""The letter R in Stanley Hellman's plot book.

Working assumption, still to confirm: a letter read as R means the lot was
reserved. A circled letter that was not read is not an R. See question 14
in open-questions.md.
"""

from __future__ import annotations

import re

_LOOKS_LIKE_R = re.compile(r"looks like R\b")
_LETTER_R = re.compile(r"\bletter R\b")

# Empty squares on the current transcription. An occupied square with an R
# stays occupied and is not listed here. Field R, row 3, lot 9 is also the
# named hold for Stan Junker.
RESERVED_R_SQUARES = (
    ("A", "1", "2", ""),
    ("A", "1", "11", ""),
    ("A", "2", "1", ""),
    ("R", "1", "13", ""),
    ("R", "1", "16", ""),
    ("R", "2", "2", ""),
    ("R", "2", "18", ""),
    ("R", "3", "4", ""),
    ("R", "3", "9", ""),
    ("R", "3", "12", ""),
    ("R", "3", "16", ""),
)


def mark_is_r(mark: str, note: str) -> bool:
    blob = f"{mark} {note}"
    return bool(_LOOKS_LIKE_R.search(blob) or _LETTER_R.search(blob))
