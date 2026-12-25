# Video script (target 2 min 40 s, limit 3 min)

Record the screen with NVDA (free, Windows) speaking and its speech viewer open, so deaf viewers can follow too. Add captions. Everything on screen is real output. If a wait is cut, say so on screen, as below.

**Prepare:** `python fetch_pages.py`, `python user_test/make_kit.py`, then in `app/`: `python web.py --saved samples/readings.json`. Close mail, chats and other tabs. Check that no name, e-mail address or account is visible.

| Time | On screen | Say |
|---|---|---|
| 0:00-0:25 | `app/samples/date_sheet.pdf` in a PDF reader. Start NVDA and let it try to read. | "This is the CBSE Class 10 date sheet. It is a picture. Listen to what a blind student's screen reader finds in it." *Let NVDA speak for 5 seconds.* "In a random sample of 150 CBSE notices from 2023 to 2026, we found 62 like this." |
| 0:25-0:50 | The app. Upload the file with the keyboard only. Caption: "Replayed from a saved Patram reading. A new page takes about a minute and a half on one T4 GPU." | "Notice Reader turns it into a web page. Patram 1.5, BharatGen's open model, reads the page. A second reader checks it. What you see is a saved reading; live, a page takes about a minute and a half." |
| 0:50-1:20 | The result. NVDA: H for headings, T for the table, Ctrl+Alt+arrow keys to the Science row. Then the link "List of dates and amounts" at the top. | *Let NVDA speak.* "Now there are headings, and a real table. Each exam day is a heading with its papers under it. Wednesday, 25 February: Science, 10:30 to 1:30." |
| 1:20-1:50 | `user_test/materials/warning-our-page.html` beside the scan. In the Reading check at the top, follow the link "1 thing to confirm". | "It also says when it is not sure. Here a label is printed sideways, and Patram missed it. So the late fee row is called 'Normal fee'. One link at the top takes me to the warning: the row itself says 'Late Fee'. It does not guess, and it does not hide it." |
| 1:50-2:15 | The results table from the README. | "Our final test: 30 new notices from 15 issuers, with the answers and the code locked first. We got 357 of 382 facts, about the same as Patram alone. On table rows we were worse, 26 against 35, because of two faults of ours. We have repaired them since. What we add is headings a blind reader can jump to, 23 against 5, and warnings when a value is doubtful." |
| 2:15-2:35 | `table-2-our-page.html` beside the scan; point at "frozen" and "freezed". | "And this is where it fails. The notice says 'freezed'. Patram quietly wrote 'frozen', and we gave no warning. Most small mistakes in our final test were silent like this. It is also slow, and Hindi is not double-checked." |
| 2:35-2:50 | README, `python evaluate.py` running. | "One command recomputes our test results. The code is open. A notice that everybody can read: that is the point." |

## Before recording
- About 300 spoken words: read once aloud with a clock. NVDA's speech is extra; shorten it, not the failure part.
- **Users:** if a session with a blind user has really taken place by then, replace the last line with what happened, in their words, with permission. If not, say: "No blind user has tested it yet. That is our next step." Never suggest otherwise.
- Say "we found", not "official figures", for the 62 of 150: it is our own survey.
