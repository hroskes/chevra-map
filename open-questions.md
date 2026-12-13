# Open questions

Running list of things the burial lists do not settle. Most of these need someone at the cemetery, reading stones and counting graves. A few can be answered by Stanley Hellman, the outgoing Chevra president, from the cemetery's own records. He wrote the plot-book pages. He is not Stan Junker.

Add new items at the bottom. When an item is answered, write the answer underneath it and set the status to answered. Leave the question in place.

Working assumptions stay assumptions until a visit or Stanley Hellman confirms them.

## Assumptions for the first CSV and maps

These are in force for `data/`, `web/`, and `print/`. None of them is confirmed on the ground. The maps are a first schematic.

1. **Row 1 faces the entrance.** "Each block" is read as each field. Row 1 is the row closest to the Liberty Road entrance. Row 2 is the next row away from the entrance, then row 3. Every field, including KK and LLL, is drawn with three rows. On the maps, row 1 is the top of the field and the top of the page is the entrance side.

2. **Lot 1 is on the left.** Lots increase left to right when row 1 is at the top. On the overview, that left is the A–J and K–S side, with Shaari Zion to the right of A–J. Left and right on the page are the reverse of left and right as you walk in from Liberty Road, so the left end of a row is on your right as you enter. The lists do not say which end is lot 1. Question 5.

3. **The printable overview follows the source photo, with the entrance at the top.** In the upper part, blue A–J is on the left and Shaari Zion Cemetery parallels it on the right. Green K–S continues straight down from J. Orange AA–JJ and pink AAA–KKK are to the right of K–S, starting where Shaari Zion ends. Each field is drawn the same height, so K lines up with AA and AAA. The plot listing board is one field tall between HH and II, which puts it beside S, and II, JJ, JJJ, and KKK continue past S. The photo itself shows the bands ending together; this equal-height reading is unconfirmed. Fields T–Z are not drawn. The source legend extends those bands through Z, ZZ, and ZZZ; the burial lists stop at S, JJ, and KKK.

4. **KK is drawn after JJ, and LLL after KKK.** Both continue one field past the source photo, toward the far end, and they line up with each other. The source photo does not label either field. The maps mark that place as assumed: a dashed edge on the overview, and “place assumed” on the field page. Question 6 is still open.

5. **Row lengths, used as the grid even where a visit may find more empty lots.** Numbering restarts at 1 each row, except J–O.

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

   Stanley Hellman's 18 and 14 are what P–S and the double- and triple-letter fields follow. A–O follow the lengths the master list actually uses. Questions 2 and 4.

6. **A burial is drawn only when its lot sits in that row's block.** In J–O the printed row is kept, and it is drawn when the lot number falls in that row's range above. Esther Birnbaum (`J 2 3`) and Hans Morgenroth (`J 3 24A`) fall outside those blocks. They stay in the CSV and appear as "not on the working grid," not as extra squares. The same treatment is used for Max Bodenheimer at HH row 2 lot 19, and for anyone else whose lot is outside the width. Questions 3 and 10.

7. **Natalie Greenfield is drawn at JJ row 1 lot 11. Susan Roedel is drawn at S row 1 lot 15.** The master-list coordinates (J row 1 lot 11 and J row 1 lot 15) are kept on the row and are not drawn. Where the two lists give different years, the later list's full date is the one stored as `date_iso`, and the master date stays in the notes. Greenfield is 2021-10-13 on the map; the master list says 10/13/20. Question 1.

8. **When the two lists name one person and disagree, the 2020–2026 list supplies the map location.** Both original lines stay on the CSV row. A match requires the same first and last name. A parenthetical nickname does not block it. Names that differ by a letter are left as two rows.

9. **A letter suffix is not drawn on the numbered square.** The lot stays as printed (`15A`), and that person is listed under “Not on a square” on the field page. Empty "A" lots are not invented. Two unsuffixed names on one lot share the cell. What the letter means on the ground is still open. Question 8 and question 9.

10. **An empty square means the lists have no burial there.** Some of those lots may be reserved. The map marks a lot reserved only from a named confirmation. One lot is reserved. Question 7.

11. **Rosedale, King David, "buried elsewhere," and rows with no field are in the CSV and off the grave map.**

12. **Two-digit death years are expanded, and marked `assumed_century` when the day is otherwise complete.** Master list: 50–99 are 1950–1999, 27–49 are 1927–1949, and 00–26 are 2000–2026. The 2020–2026 list's own two-digit years 20–26 are 2020–2026 and are marked `exact`, because that file is the 2020s. A four-digit year in either file is `exact`. Partial dates and year-only dates stay out of `date_iso`. A visit or a stone is still the check on any single year.

13. **The same grave and the same date are one person, even when the spelling differs.** Susan Kaufman and Kaufmann Susan are one row. Egon Guttman and Guttmann are one row. Dora Weiss (Blum) is one row. When the later list gives the field and row and no lot, and the first names are close, the master-list lot is used. That is how Harry Honick is drawn at III row 2 lot 14, the Harvey Honick grave. Question 12.

14. **The plot listing board is one field tall, between HH and II, beside S.** You first placed it between HH and II. Giving every field the same height then puts that one-field board directly to the right of S. The words are written in the board, not beside the figure. The source photo only says the board is toward the far end. Question 11.

## 1. Natalie Greenfield and Susan Roedel in field J

- Status: open
- How to answer: visit. Read the stones at J row 1 lot 11, J row 1 lot 15, JJ row 1 lot 11, and S row 1 lot 15.

The master list puts both women in field J. The 2020–2026 list puts them somewhere else. The working assumption is that the master list is wrong.

Lot 11, row 1, has two master-list lines:

- `Eick Julius J 1 11` (no date)
- `Greenfield Natalie J 1 11 10/13/20`

Olga Eick is the next grave: `Eick Olga J 1 12 9/14/93`. Julius and Olga are the pair on 11 and 12. Natalie is the extra name on Julius's lot. The later list says `Natalie Greenfield 10/13/2021 Field JJ, Row 1, Lot 11`. The day matches. The year does not: the master list says 2020, the later list says 2021. The stone should have the date.

Lot 15, row 1, has only Susan:

- `Roedel Susan J 1 15 1/13/22`

Nobody else is on J row 1 lot 15. The later list says `Susan Roedel 1/13/2022 Field S, Row 1, Lot 15`. The number 15 is also used on row 2, which is a different grave if J is numbered straight through: `Prager Nathan J 2 15`, with `Neuhof Bertha J 2 15A 6/??/81` beside him. Irma Prager is lot 16 on that row.

If the assumption holds, field J row 1 ends at lot 14 plus Chaim Birnbaum at 14A, and Susan's row-1 lot 15 was never a J grave.

## 2. Do fields J through O number straight through the three rows?

- Status: open
- How to answer: visit. Walk each row and read the lot numbers on the stones.

The lists do not restart at 1 in these fields. K reads as 14 per row: 1–14, 15–28, 29–42. L, M, N, and O read as 16 per row: 1–16, 17–32, 33–48. J matches K's 14-wide blocks once Greenfield and Roedel are set aside (question 1), except the two lines in question 3.

What to check: a stone in K row 2 should bear a number in the teens or twenties, not a restarted 1. The same test in L through O should show the thirties and forties on row 3. O's list has every number from 1 through 47 and no 48, so look for whether lot 48 exists and is empty.

## 3. Two J lines that fall outside those blocks

- Status: open
- How to answer: visit.

- `Birnbaum Esther J 2 3 9/25/09`. Row 1 lot 3 is already Eugen Baer, with Hedwig Baer in lot 4. Frieda Birnbaum is J row 1 lot 14, and Chaim Birnbaum is 14A.
- `Morgenroth Hans J 3 24A 5/8/85`. Lot 24 on row 2 is Manny Rosenbusch, with Betty Rosenbusch in lot 25.

Find Esther's stone and Hans's stone, and note the field, row, and lot actually cut there.

## 4. How many graves are in each row of fields A through I?

- Status: open
- How to answer: visit. Count the graves in each row, including empties.

These fields restart at 1 every row. The highest lot number in the master list, which is the working row length:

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

Stanley Hellman said every single-letter field has 18 lots per row. P, Q, R, and S do match 18 and do restart. A through I never go past the lengths above, and several rows are filled from 1 through that last number. D at 13 and I at 15 are the odd ones to count twice.

Also confirm there are three rows and no fourth.

The plot book is evidence, not an answer. The field A page has three columns, labeled I, II, and III, and each is 14 boxes deep before the torn edge. The field B page numbers a run of 12 in column I and draws 1A and 2A as extra boxes, not as lots 13 and 14. Two X boxes sit above that run and have no lot numbers. The field R page has three rows of 18. The widths on the map are unchanged.

## 5. Which end of a row is lot 1, and which side of a field is row 1?

- Status: open. The first map assumes an answer for row 1 only. See the assumptions at the top.
- How to answer: visit. The source photo shows field bands only. It does not show the direction of the numbers.

Stand in one field whose occupants we trust, such as field A or field L, and record which physical end is lot 1 and which side is row 1. One confident example is enough if the cemetery uses the same direction everywhere. If a field breaks the pattern, note that field.

The plot book is evidence, not an answer, and it does not say which end faces the entrance. On the field A page the written numbers in column I run downward, with the higher numbers at the labeled end. Field B's column I runs from 12 downward to 1. Field R's row 1 runs from 1 at the labeled end downward. Row 3 on that page also has a second set of numbers down the right edge, 18 at the top and counting down. The transcription stores those as margin numbers and does not use them as the lot. The map's direction is unchanged. Columns labeled I, II, and III on fields A and B are read as rows 1, 2, and 3 in the transcription. That is a reading of the labels, not a survey.

## 6. Where are fields KK and LLL?

- Status: open. The maps draw KK directly after JJ, and LLL directly after KKK, both toward the far end. That place is still unconfirmed. See assumption 4.
- How to answer: visit, or Stanley Hellman if he has a current field diagram.

Neither field is labeled on `cemetery map.png`. LLL was added after that image. KK appears only in the 2025–2026 burials (the master list stops at JJ and KKK). The later list uses both, so the graves exist. We need the walk order: KK relative to JJ, LLL relative to KKK, and whether each row has 14 lots.

## 7. Which empty lots are reserved?

- Status: open
- How to answer: Stanley Hellman, or the cemetery's plot book. A visit can see an empty space. It cannot tell a reserved lot from an unused one unless the marker says so.

Some empties are held for a surviving spouse. The burial lists never mark those. Until there is a named list, an empty square only means no burial is recorded. It may still be reserved.

Three plot-book pages are now transcribed, and this question stays open for every empty lot outside question 14. Those pages have letters that look like R, circles, X marks, a green hatch on field A, and strikeouts. The same kinds of marks sit on graves that already have a burial. No note on these pages writes the word reserved, and no note says to give a lot to an indigent person if someone is moved. A circled R is the proposed reservation mark in question 14. It is not applied until Stanley Hellman confirms it. A name written on an empty lot is kept for review. It is not marked reserved from the ink alone. The other marks are question 13.

One lot is marked reserved from a named confirmation. Stan Junker is living. He reserved the lot next to his wife, Paula Junker, field R, row 3, lot 10. The plot book writes his name on the neighboring empty box. That box lines up with row 1's lot 9, so field R, row 3, lot 9 is the reserved square. The lot number is inferred from that alignment. The public map and the printable index mark the square reserved and do not print his name. Staff view does. The first name in the transcription stays uncertain. The confirmation is `data/reservations.csv`, not a change to the plot-book reading. The circled letter on his box is the same mark as question 14. That question is why the other boxes stay unmarked.

## 8. What is a letter-suffix lot on the ground?

- Status: open
- How to answer: visit. Look at one or two, then say whether the rest look the same.

The master list has graves such as `Birnbaum Chaim J 1 14A` beside Frieda at 14, and several in field B (`Deutsch Elsa B 2 1A` beside Johanna Lieberman at lot 1). We need to know whether the "A" is a separate grave cut beside that number, a second burial in the same grave, or a list-keeping habit. Until then the map does not put the suffix name inside the numbered square. It lists the person under “Not on a square” on that field’s page.

Field B has seven of these. C, D, E, and F have a few. K has 14A, 15A, 28A, and 29A.

The field B plot-book page draws 1A and 2A as their own boxes. On row 1 those boxes are empty. Names the lists give a letter suffix are often written above the next numbered box, not inside it: Kurt Mayer, Toni Schurman, Regina Riesenfeld, and Mathilde Belfer. The page does not say whether the letter is a separate grave. The map still leaves those names off the numbered square.

## 9. Two names on one lot number, with no letter

- Status: open
- How to answer: visit the examples below. The CSV pass should list every other case.

Some of these are a couple sharing a number. Some look like a duplicate line. The stones will tell them apart.

- K row 1 lot 1: Herbert Nussbaum and Ernest Rothschild
- K row 3 lot 32: Erna May and Frieda Mayer, with Mathilde Mayer on lot 34
- C row 3 lot 8: Henry Kartman and Frieda Weil. The field B plot-book page also writes Frieda Weil on column III, in line with lot 8, dated Apr 8, 62. The lists leave B row 3 lot 8 empty. She stays at C.
- D row 1 lot 11: Emil Burger, Fred Kaufmann, and Lina Zellermayer at 11A
- D row 1 lot 13: Agnes Blank and Frieda Mendel
- I row 1 lot 8: Sara Bugatch, plus Ilie Riszel (9/12/83) and Ilie Rizel (9/11/83), which may be one person entered twice

## 10. HH row 2 lot 19

- Status: open
- How to answer: visit, or check the plot book.

Double-letter fields otherwise stop at 14. The master list has `Bodenheimer Max HH 2 19 11/24/13`. Every other HH lot fits 1–14. Confirm whether lot 19 is real.

## 11. Field order and the edges of each field

- Status: open
- How to answer: visit, with the source photo in hand.

The photo labels A at the Liberty Road entrance and S, JJ, and KKK at the far end. The color bands group A–J, then the later single letters, then the double letters, then the triple letters. The lists use A–S, AA–JJ, and AAA–KKK only. Walk the bands and confirm the order of the unlabeled fields, and where one field stops and the next starts. The printable map gives every field the same height, so K lines up with AA and AAA. It draws the plot listing board as one field between HH and II, which puts the board beside S, and lets II, JJ, JJJ, and KKK continue past S. Confirm the equal heights and that spot.

## 12. Places where the two lists disagree, other than Greenfield and Roedel

- Status: open
- How to answer: visit, or the plot book.

The first map uses the 2020–2026 list when both lines name a grave. These four are the other disagreements. Michael Eisenberg's later lot is 18, and the working grid for JJ only runs to 14, so he is left off the drawing.

- Joseph Cotton: master list JJ row 1 lot 8, later list JJ row 1 lot 7
- Michael Eisenberg: master list JJ row 1 lot 14, later list JJ row 1 lot 18
- Doris Fox: master list P row 3 lot 8, later list P row 3 lot 6. Lot 6 already has David Berzon in the master list.
- Sara Kovacs: master list JJ row 3 lot 3, later list JJ row 3 lot 4

Same grave and same date are drawn once when the spelling differs: Susie Schwarz / Schwartz at R row 3 lot 15, Susan and Naomi Propper / Proper, Susan Kaufman / Kaufmann at CCC row 2 lot 6, Egon Guttman / Guttmann at GG row 3 lot 7, and Dora Weiss (Blum) at BB row 1 lot 4. Harry Honick in the later list has no lot number; the master list's Harvey Honick, III row 2 lot 14, same date, is used for the square. Question the stone if Harry and Harvey might be different people.

## 13. What do the marks in Stanley Hellman's plot book mean?

- Status: open
- How to answer: Stanley Hellman. A visit can confirm a name. It cannot decode a letter, a circle, or an X unless the book or he says what it means.

Stanley Hellman, the outgoing Chevra president, wrote these pages. Stan Junker is a different person. He is living, and his name is on field R, row 3, lot 9.

Three pages are transcribed in `data/plot-book.csv`. Field A is `Stanley book scans/Scan_20261207_210842.jpg`, field B is `Scan_20261207_210905.jpg`, and field R is `Scan_20261207_211203.jpg`. A reading that is not secure is marked uncertain. The comparison is `data/plot-book-review.csv`. Nothing on these pages changes a square on the map.

A circled R has a proposed meaning, listed lot by lot in question 14. It is not applied yet. The other marks are still unexplained: an X, a green hatch across two boxes on field A, strikeouts, a filled circle, and a circle drawn over part of a date. Question 7 stays open for every empty lot that is not in question 14's list.

One confirmation is recorded outside these pages. Stan Junker reserved the lot next to Paula Junker. That fact is `data/reservations.csv`, and it marks field R, row 3, lot 9 reserved. The circled letter on his box is part of question 14. The handwriting of his first name stays uncertain in the transcription.

The book writes names on some lots the lists leave empty. The clear ones are Ester Fox (field A, row 2, inferred lot 1), Suzanne Sachs (field R, row 2, inferred lot 2), Susan Balaban (field R, row 2, inferred lot 18), Tonia London (field R, row 3, inferred lot 4), Arlene Fleischmann (field R, row 3, inferred lot 12), and Hannah Baer (field R, row 3, inferred lot 16). Other names on field A, and the overwritten boxes on field R row 1 lots 12 through 18, were not read securely.

The book writes Jane Maytin on field R, row 2, in line with lot 7. The lists have her in field R, row 2, with no lot. The map is unchanged.

Garry Edwin Pretsfelder is written above the field B grid, with no row or lot. The date looks like Oct 5, 57. The lists have 10/5/54. The year digit should be checked by a person. It was not changed to match the lists. A separate margin note above that grid has a first name that looks like Helene, a date Nov 26, 55, and a surname that was not read. It is not matched to Sherry Helene Freedman.

Words above the Row 3 label on the field R page were not read. They are not transcribed as a cemetery name. The field B page writes Albert Kramer where the lists have Alfred Kramer, and the field R page writes Meyer Schwartz where the lists have Meyer Schwarz. Both stay as differences.

## 14. Does a circled R mean the lot was reserved?

- Status: open
- How to answer: Stanley Hellman. Ask him what the circled R means, then walk the empty lots below.

The proposed reading is that a circled R means the lot was reserved. Where the lists now record a burial, the person was later buried in a lot that had been reserved. The word "reserved" is not written on these pages, and it is not in the two burial-list PDFs. The map does not use this reading yet. Field R, row 3, lot 9 is reserved because Stan Junker reserved it, not because of the mark. Every other lot below stays as the lists have it until this question is answered.

Empty in the lists. If the reading holds, these are still reserved:

- Ester Fox, field A, row 2, inferred lot 1. The circled letter looks like R, and the letter itself was not secure.
- Suzanne Sachs, field R, row 2, inferred lot 2. The circled letter looks like R.
- Susan Balaban, field R, row 2, inferred lot 18. The circled letter looks like R.
- Tonia London, field R, row 3, inferred lot 4. A letter R is written in the box. It was not recorded as circled.
- Arlene Fleischmann, field R, row 3, inferred lot 12. The circled letter looks like R.
- Hannah Baer, field R, row 3, inferred lot 16. The circled letter looks like R or A, and the letter was not secure.
- Stanley Junker, field R, row 3, inferred lot 9. The circled letter looks like R. He is living, and this lot is already marked reserved from his own confirmation. The first name in the transcription stays uncertain.
- Cohen, field A, row 1, inferred lot 11. The surname is clear, the first name was not read, and there is no date. A letter R is written to the right. It was not recorded as circled.
- Cohen, field A, row 1, lot 2. The surname is clear, the first name was not read, and there is no date. A letter to the right looks like R and was not secure.

Occupied in the lists. If the reading holds, these were reserved and then used:

- Henry P. Cohn, field A, row 3, inferred lot 3. The book has no date. The lists have Henry Cohn, 6/26/01. The circled letter looks like R, and the letter was not secure.
- Alfred Kleeman, field R, row 2, inferred lot 5. The book date is 6/28/18, and the lists agree. The circled letter looks like R.
- Meyer Schwartz, field R, row 3, inferred lot 14. The book date is 8/22/23. The lists have Meyer Schwarz on that date. The circled letter looks like R.
- Sylvia Kinzer, field R, row 3, inferred lot 7. The name was not fully secure, the book has no date, and a line crosses the name. The lists have Sylvia Kinzer, 5/19/2023. The circled letter looks like R.
- Ruth Cohen, field A, row 1, inferred lot 13. The first name looks like Ruth and was not secure. The book date is 8/28/10, and the lists have Ruth Cohen there. A letter to the right looks like R. It was not recorded as circled.

The name was not read, and the box still has a circled letter:

- Field R, row 1, lot 13. Empty in the lists. Several names are written over each other and struck through. The circled letter looks like R.
- Field R, row 1, lot 16. Empty in the lists. The box is scribbled. The circled letter looks like R.
- Field R, row 1, lot 15. The lists have Steven Albersheim, 6/8/17. The circled letter was not read.
- Field R, row 1, inferred lot 17. The lists have Edith Lowenstein, 12/31/2023. The box is scribbled. The circled letter was not read as R.

Related ink, not yet read as that same R. Ask whether it is the same mark:

- Philip Deitchman, field R, row 2, inferred lot 4. Empty in the lists. The first name is clear, and the surname was not secure. A letter at the end of the name was not read. Heidi Deitchman is the burial at field R, row 2, lot 3.
- Ilse Kahn, field A, row 2, inferred lot 14. The book date is 3/17/17, and the lists have her there. A circled mark inside the box was not read.
- An empty field A box crossed with an X, with no lot numeral. It lines up with the upper green-hatch box. The circled letter inside was not read.
- A field A box labeled 5A, crossed with an X, with no name. The circled letter inside was not read. Numbered lot 5 is a different square.

A filled circle by Robert Wolfson, field R, row 2, inferred lot 14, and a circle over part of Walter Straus's date at field R, row 1, lot 6, stay in question 13. They were not read as a circled R.
