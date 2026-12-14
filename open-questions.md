# Open questions

Things the burial lists do not settle. Add a new question under the theme it belongs to, and keep its number. When one is answered, write the answer underneath and set the status to answered. Leave the question in place.

Stanley Hellman wrote the plot book. Nothing in this file changes a square until the matching assumption below and `scripts/build_dataset.py` are updated.

## Working assumptions

These are in force for `data/`, `web/`, and `print/`. None is confirmed on the ground.

1. **Row 1 faces the entrance.** Each field, including KK and LLL, has three rows. Row 1 is closest to Liberty Road. On the maps it is the top of the field, and the top of the page is the entrance.

2. **Lot 1 is on the left.** Lots increase left to right when row 1 is at the top. On the overview that left is the A–J and K–S side, with Shaari Zion to the right of A–J. Left and right on the page are the reverse of left and right as you walk in from Liberty Road. [Question 5](#q5).

3. **The overview follows the source photo, with the entrance at the top.** Blue A–J is on the left and Shaari Zion parallels it on the right. Green K–S continues down from J. Orange AA–JJ and pink AAA–KKK are to the right of K–S, starting where Shaari Zion ends. Each field is the same height, so K lines up with AA and AAA. The plot listing board is one field tall between HH and II, beside S, and II, JJ, JJJ, and KKK continue past S. The photo shows the bands ending together, so the equal heights are unconfirmed. Fields T–Z are not drawn. The source legend runs through Z, ZZ, and ZZZ. The lists stop at S, JJ, and KKK. [Question 11](#q11).

4. **KK is drawn after JJ, and LLL after KKK.** Both continue one field past the source photo, toward the far end, and they line up. A dashed edge marks that place, and the field page says "place assumed." [Question 6](#q6).

5. **These row lengths are the grid, even where a visit may find more empty lots.** Numbering restarts at 1 each row, except J–O. Stanley Hellman's 18 and 14 are what P–S and the double- and triple-letter fields follow. A–O follow the lengths the master list uses. [Question 2](#q2) and [question 4](#q4).

| Fields | Lots per row | Numbering |
| --- | --- | --- |
| A | 14 | restarts |
| B, C | 12 | restarts |
| D | 13 | restarts |
| E, F | 14 | restarts |
| G, H | 16 | restarts |
| I | 15 | restarts |
| J, K | 14 | continuous: 1–14, 15–28, 29–42 |
| L, M, N, O | 16 | continuous: 1–16, 17–32, 33–48 |
| P, Q, R, S | 18 | restarts |
| AA–JJ and KK | 14 | restarts |
| AAA–KKK and LLL | 14 | restarts |

6. **A burial is drawn only when its lot sits in that row's block.** In J–O the printed row is kept. Esther Birnbaum (`J 2 3`), Hans Morgenroth (`J 3 24A`), and Max Bodenheimer (HH row 2 lot 19) fall outside. They stay in the CSV and are not drawn as squares. [Question 3](#q3) and [question 10](#q10).

7. **Natalie Greenfield is drawn at JJ row 1 lot 11. Susan Roedel is drawn at S row 1 lot 15.** The master-list coordinates stay on the row and are not drawn. Where the dates disagree, `date_iso` uses the later list. Greenfield is 2021-10-13. The master list says 10/13/20. [Question 1](#q1).

8. **When the two lists name one person and disagree, the 2020–2026 list supplies the map location.** Both original lines stay on the row. A match needs the same first and last name. A parenthetical nickname does not block a match. Names that differ by a letter stay as two rows, unless assumption 13 applies.

9. **A letter suffix is not drawn on the numbered square.** The lot stays as printed (`15A`). That person is listed under "Not on a square." Empty "A" lots are not added. Two unsuffixed names on one lot share the cell. [Question 8](#q8) and [question 9](#q9).

10. **An empty square means the lists have no burial there.** A row in `data/reservations.csv` is a named hold and is reserved. An R in the plot book is also read as reserved. [Question 14](#q14). Every other empty lot is [question 7](#q7).

11. **Rosedale, King David, buried elsewhere, and rows with no field stay in the CSV and off the grave map.**

12. **Two-digit death years are expanded.** On the master list, a complete day is `assumed_century`: 50–99 are 1950–1999, 27–49 are 1927–1949, and 00–26 are 2000–2026. On the 2020–2026 list, years 20–26 are 2020–2026 and `exact`. A four-digit year is `exact`. Partial dates and year-only dates stay out of `date_iso`. A stone is still the check on any single year.

13. **The same grave and the same date are one person, even when the spelling differs.** Susan Kaufman and Kaufmann Susan are one row, as are Egon Guttman and Guttmann, and Dora Weiss (Blum). When the later list gives the field and row and no lot, and the first names are close, the master-list lot is kept. That is how Harry Honick is drawn at III row 2 lot 14, the Harvey Honick grave. [Question 12](#q12).

14. **The plot listing board is one field tall, between HH and II, beside S.** The words are written in the board. The source photo only says the board is toward the far end. [Question 11](#q11).

15. **An R in the plot book means the lot was reserved.** On the transcribed pages, a letter read as R, including a circled R, is a reservation. An empty lot with that mark is drawn reserved, and the book name stays off the public map. A lot that already has a burial stays occupied. Stanley Hellman has not confirmed the reading. Some letters were not secure. The lots are [question 14](#q14).

## In use, still to confirm

#### 14. Does an R in the plot book mean the lot was reserved?

- Status: working assumption, still to confirm with Stanley Hellman
- The maps use this reading

A letter read as R, including a circled R, means the lot was reserved. Where the lists already record a burial, that lot was reserved and then used, and the square stays occupied. The word reserved is not written on these pages or in the two burial-list PDFs. The public map marks an empty lot reserved and does not print the book name. A circled letter that was not read is not treated as an R.

Empty in the lists. These are drawn reserved:

- Ester Fox, field A, row 2, inferred lot 1. The circled letter looks like R, and the letter was not secure.
- Suzanne Sachs, field R, row 2, inferred lot 2. The circled letter looks like R.
- Susan Balaban, field R, row 2, inferred lot 18. The circled letter looks like R.
- Tonia London, field R, row 3, inferred lot 4. A letter R is written in the box. It was not recorded as circled.
- Arlene Fleischmann, field R, row 3, inferred lot 12. The circled letter looks like R.
- Hannah Baer, field R, row 3, inferred lot 16. The circled letter looks like R or A, and the letter was not secure.
- Stanley Junker, field R, row 3, inferred lot 9. The circled letter looks like R. He is living. This lot is also the named hold in `data/reservations.csv`, next to Paula Junker at lot 10. The first name in the transcription stays uncertain. Internal view shows his name. The public map does not.
- Cohen, field A, row 1, inferred lot 11. The surname is clear, the first name was not read, and there is no date. A letter R is written to the right. It was not recorded as circled.
- Cohen, field A, row 1, lot 2. The surname is clear, the first name was not read, and there is no date. A letter to the right looks like R and was not secure.
- Field R, row 1, lot 13. Several names are written over each other and struck through. None was read. The circled letter looks like R.
- Field R, row 1, lot 16. The box is scribbled. No name was read. The circled letter looks like R.

Occupied in the lists. These stay occupied:

- Henry P. Cohn, field A, row 3, inferred lot 3. The book has no date. The lists have Henry Cohn, 6/26/01. The circled letter looks like R, and the letter was not secure.
- Selma Kahn, field A, row 2, inferred lot 4. The first name looks like Selma and was not secure. The book date is Jul 22, 88, and the lists have her there. A letter to the right looks like R.
- Rosa Kahn, field A, row 3, inferred lot 13. A letter to the right looks like R. The lists have her there.
- Clara Salazar, field A, row 3, inferred lot 12. A letter to the right looks like R. The lists have her there.
- Alfred Kleeman, field R, row 2, inferred lot 5. The book date is 6/28/18, and the lists agree. The circled letter looks like R.
- Meyer Schwartz, field R, row 3, inferred lot 14. The book date is 8/22/23. The lists have Meyer Schwarz on that date. The circled letter looks like R.
- Sylvia Kinzer, field R, row 3, inferred lot 7. The name was not fully secure, the book has no date, and a line crosses the name. The lists have Sylvia Kinzer, 5/19/2023. The circled letter looks like R.
- Ruth Cohen, field A, row 1, inferred lot 13. The first name looks like Ruth and was not secure. The book date is 8/28/10, and the lists have Ruth Cohen there. A letter to the right looks like R. It was not recorded as circled.

Not read as an R. These are not reserved from the mark:

- Field R, row 1, lot 15. The lists have Steven Albersheim, 6/8/17. The circled letter was not read.
- Field R, row 1, inferred lot 17. The lists have Edith Lowenstein, 12/31/2023. The box is scribbled. The circled letter was not read as R.
- Philip Deitchman, field R, row 2, inferred lot 4. Empty in the lists. The first name is clear, and the surname was not secure. A letter at the end of the name was not read. Heidi Deitchman is the burial at field R, row 2, lot 3.
- Ilse Kahn, field A, row 2, inferred lot 14. The book date is 3/17/17, and the lists have her there. A circled mark inside the box was not read.
- An empty field A box crossed with an X, with no lot numeral. It lines up with the upper green-hatch box. The circled letter inside was not read.
- A field A box labeled 5A, crossed with an X, with no name. The circled letter inside was not read. Numbered lot 5 is a different square.

## Ask Stanley Hellman

A visit can confirm a name or see an empty space. It cannot decode a mark other than the R already in use, and it cannot tell whether an empty lot without an R is reserved.

### Marks

#### 13. What do the marks in the plot book mean?

- Status: open
- Ask Stanley Hellman.

Three pages are transcribed in `data/plot-book.csv`. Field A is `Stanley book scans/Scan_20261207_210842.jpg`, field B is `Scan_20261207_210905.jpg`, and field R is `Scan_20261207_211203.jpg`. A doubtful reading stays uncertain. The comparison is `data/plot-book-review.csv`.

An R is [question 14](#q14). The maps use that reading, and it is still to confirm. The other marks are still unexplained, and the same kinds of marks sit on graves that already have a burial: an X, a green hatch across two boxes on field A, strikeouts, a filled circle, and a circle over part of a date. The filled circle is by Robert Wolfson, field R, row 2, inferred lot 14. The circle on a date is Walter Straus, field R, row 1, lot 6. Internal view draws each of these marks on its square. A circled X, a plain X, or a hatch with no lot number is listed under that field. The public map does not show them.

Readings still to confirm:

- Garry Edwin Pretsfelder is written above the field B grid, with no row or lot. The date looks like Oct 5, 57. The lists have 10/5/54. The year was not changed to match the lists.
- A margin note above that grid has a first name that looks like Helene, the date Nov 26, 55, and a surname that was not read. It is not matched to Sherry Helene Freedman.
- Words above the Row 3 label on the field R page were not read.
- Field B writes Albert Kramer where the lists have Alfred Kramer. Field R writes Meyer Schwartz where the lists have Meyer Schwarz.
- Jane Maytin is on field R, row 2, in line with lot 7. The lists have her in field R, row 2, with no lot.
- Other names on field A, and the overwritten boxes on field R row 1 lots 12 through 18, were not read securely. Empty lots with an R are question 14 and are drawn reserved.

### Reservations

#### 7. Which empty lots are reserved?

- Status: open
- Ask Stanley Hellman, or use the cemetery's records.

Some empty lots are held for a surviving spouse. The burial lists never say which. An empty lot with an R is reserved under [question 14](#q14). Every other empty lot stays open here.

One named hold is recorded in `data/reservations.csv`. Stan Junker is living. He reserved the lot next to his wife, Paula Junker, field R, row 3, lot 10. The plot book writes his name on the neighboring empty box. That box lines up with row 1 lot 9, so field R, row 3, lot 9 is the reserved square, and the lot number is inferred. The public map and the printable index mark the square reserved and do not print his name. Internal view does. The first name in the transcription stays uncertain.

No note on the transcribed pages writes the word reserved, or says to give a lot to an indigent person if someone is moved. A name on an empty lot without an R is kept for review. It is not marked reserved from the ink.

## Visit

These need a stone, a count, or a walk.

### Layout

#### 5. Which end of a row is lot 1, and which side of a field is row 1?

- Status: open. The map assumes row 1 faces the entrance and lot 1 is on the left. See assumptions 1 and 2.
- Visit. The source photo shows field bands only.

Stand in one field whose occupants we trust, such as field A or field L, and record which physical end is lot 1 and which side is row 1. One confident example is enough if the cemetery uses the same direction everywhere. If a field breaks the pattern, note that field.

The plot book does not say which end faces the entrance. On field A, the numbers in column I run downward, with the higher numbers at the labeled end. Field B's column I runs from 12 down to 1. Field R's row 1 runs from 1 at the labeled end downward. Row 3 on that page also numbers the right edge, 18 at the top and counting down. Those are stored as margin numbers and are not used as the lot. Columns labeled I, II, and III on fields A and B are read as rows 1, 2, and 3. That is a reading of the labels, not a survey.

#### 11. Field order and the edges of each field

- Status: open
- Visit, with the source photo in hand.

The photo labels A at the Liberty Road entrance and S, JJ, and KKK at the far end. The bands group A–J, then the later single letters, then the double letters, then the triple letters. The lists use A–S, AA–JJ, and AAA–KKK only. Walk the bands and confirm the order of the unlabeled fields, where one field stops and the next starts, the equal heights, and the listing board between HH and II beside S. See assumptions 3 and 14.

#### 6. Where are fields KK and LLL?

- Status: open. The maps draw KK after JJ and LLL after KKK, toward the far end. See assumption 4.
- Visit, or ask Stanley Hellman if he has a current field diagram.

Neither field is labeled on `cemetery map.png`. LLL was added after that image. KK appears only in the 2025–2026 burials. The master list stops at JJ and KKK. The later list uses both, so the graves exist. Record KK relative to JJ, LLL relative to KKK, and whether each row has 14 lots.

### Numbering

#### 4. How many graves are in each row of fields A through I?

- Status: open
- Visit. Count the graves in each row, including empties, and confirm there is no fourth row.

These fields restart at 1 every row. The working length is the highest lot number in the master list:

| Field | Lots per row |
| --- | --- |
| A | 14 |
| B | 12 |
| C | 12 |
| D | 13 |
| E | 14 |
| F | 14 |
| G | 16 |
| H | 16 |
| I | 15 |

Stanley Hellman said every single-letter field has 18 lots per row. P, Q, R, and S match 18 and restart. A through I never go past the lengths above, and several rows are filled from 1 through that last number. Count D at 13 and I at 15 twice.

The plot book is evidence for these widths, not a survey. Field A has three columns, labeled I, II, and III, and each is 14 boxes deep before the torn edge. Field B numbers a run of 12 in column I and draws 1A and 2A as extra boxes, not as lots 13 and 14. Two X boxes sit above that run and have no lot numbers. Field R has three rows of 18.

#### 2. Do fields J through O number straight through the three rows?

- Status: open
- Visit. Walk each row and read the lot numbers on the stones.

The lists do not restart at 1 in these fields. K reads as 14 per row: 1–14, 15–28, 29–42. L, M, N, and O read as 16 per row: 1–16, 17–32, 33–48. J matches K's 14-wide blocks once Greenfield and Roedel are set aside ([question 1](#q1)), except the two lines in [question 3](#q3).

A stone in K row 2 should bear a number in the teens or twenties, not a restarted 1. The same test in L through O should show the thirties and forties on row 3. O's list has every number from 1 through 47 and no 48, so look for whether lot 48 exists and is empty.

#### 10. HH row 2 lot 19

- Status: open
- Visit, or check a plot-book page for HH. The transcribed pages are A, B, and R.

Double-letter fields otherwise stop at 14. The master list has `Bodenheimer Max HH 2 19 11/24/13`. Every other HH lot fits 1–14. Confirm whether lot 19 is real.

### People the lists place differently

#### 1. Natalie Greenfield and Susan Roedel in field J

- Status: open
- Visit. Read the stones at J row 1 lot 11, J row 1 lot 15, JJ row 1 lot 11, and S row 1 lot 15.

The master list puts both women in field J. The 2020–2026 list puts them somewhere else. The working assumption is that the master list is wrong. See assumption 7.

Lot 11, row 1, has two master-list lines: `Eick Julius J 1 11` (no date) and `Greenfield Natalie J 1 11 10/13/20`. Olga Eick is next: `Eick Olga J 1 12 9/14/93`. Julius and Olga are the pair on 11 and 12. The later list says Natalie Greenfield, 10/13/2021, field JJ, row 1, lot 11. The day matches. The year does not.

Lot 15, row 1, has only `Roedel Susan J 1 15 1/13/22`. The later list says Susan Roedel, 1/13/2022, field S, row 1, lot 15. Lot 15 is also used on row 2: `Prager Nathan J 2 15`, with `Neuhof Bertha J 2 15A 6/??/81` beside him and Irma Prager at lot 16. If the assumption holds, field J row 1 ends at lot 14 plus Chaim Birnbaum at 14A.

#### 3. Two J lines that fall outside those blocks

- Status: open
- Visit. Find each stone and note the field, row, and lot cut there.

- `Birnbaum Esther J 2 3 9/25/09`. Row 1 lot 3 is already Eugen Baer, with Hedwig Baer in lot 4. Frieda Birnbaum is J row 1 lot 14, and Chaim Birnbaum is 14A.
- `Morgenroth Hans J 3 24A 5/8/85`. Lot 24 on row 2 is Manny Rosenbusch, with Betty Rosenbusch in lot 25.

#### 12. Other places where the two lists disagree

- Status: open
- Visit, or check the plot book for these fields.

The map uses the 2020–2026 list when both lines name one person. See assumption 8. Michael Eisenberg's later lot is 18, and JJ only runs to 14, so he is left off the drawing.

- Joseph Cotton: master list JJ row 1 lot 8, later list JJ row 1 lot 7
- Michael Eisenberg: master list JJ row 1 lot 14, later list JJ row 1 lot 18
- Doris Fox: master list P row 3 lot 8, later list P row 3 lot 6. Lot 6 already has David Berzon.
- Sara Kovacs: master list JJ row 3 lot 3, later list JJ row 3 lot 4

The same grave and the same date are drawn once when the spelling differs: Susie Schwarz / Schwartz at R row 3 lot 15, Susan and Naomi Propper / Proper, Susan Kaufman / Kaufmann at CCC row 2 lot 6, Egon Guttman / Guttmann at GG row 3 lot 7, and Dora Weiss (Blum) at BB row 1 lot 4. Harry Honick in the later list has no lot number. Harvey Honick, III row 2 lot 14, same date, supplies the square. Read the stone if Harry and Harvey might be different people.

### What shares a square

#### 8. What is a letter-suffix lot on the ground?

- Status: open
- Visit. Look at one or two, then say whether the rest look the same.

The master list has `Birnbaum Chaim J 1 14A` beside Frieda at 14, and `Deutsch Elsa B 2 1A` beside Johanna Lieberman at lot 1. The letter may be a separate grave beside that number, a second burial in the same grave, or a habit of the list. Until then that person is listed under "Not on a square." See assumption 9.

Field B has seven of these. C, D, E, and F have a few. K has 14A, 15A, 28A, and 29A. The field B page draws 1A and 2A as their own boxes, empty on row 1. Kurt Mayer, Toni Schurman, Regina Riesenfeld, and Mathilde Belfer are written above the next numbered box. The page does not say whether the letter is a separate grave.

#### 9. Two names on one lot number, with no letter

- Status: open
- Visit the lots below. Any other shared number should stay in the CSV review.

Some of these are a couple sharing a number. Some look like a duplicate line.

- K row 1 lot 1: Herbert Nussbaum and Ernest Rothschild
- K row 3 lot 32: Erna May and Frieda Mayer, with Mathilde Mayer on lot 34
- C row 3 lot 8: Henry Kartman and Frieda Weil. The field B page also writes Frieda Weil on column III, in line with lot 8, dated Apr 8, 62. The lists leave B row 3 lot 8 empty. She stays at C.
- D row 1 lot 11: Emil Burger, Fred Kaufmann, and Lina Zellermayer at 11A
- D row 1 lot 13: Agnes Blank and Frieda Mendel
- I row 1 lot 8: Sara Bugatch, plus Ilie Riszel (9/12/83) and Ilie Rizel (9/11/83), which may be one person entered twice
