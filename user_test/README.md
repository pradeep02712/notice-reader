# Test with blind screen-reader users

**Status: not run yet.** No blind or low-vision person has tried the app. Until sessions are recorded in `sessions.csv`, nobody may write that users liked, approved or tested it.

## What we want to learn
1. Can a screen-reader user find the last date, who the notice is for, and what to send, in a scanned notice?
2. Is that different with our page and with the tool they use today?
3. Do they notice our "unclear" warnings, and do they know what to do then?

With 2 or 3 people this shows problems, not percentages. Report it as "what happened to 3 people".

## Who
2 or 3 adults who use a screen reader every day (NVDA, JAWS, TalkBack or VoiceOver) and read English. They use their own device and their own settings. Pay them for the hour if you can.

## Before the session (15 minutes)
1. Run `python make_kit.py`. It fills `materials/`.
2. Send the files a few minutes before the call, not the day before, in the order the table below gives.
3. Open one page yourself with NVDA, so you know what they will hear.
4. Read out the consent text and note the answer.

## Order
Everybody uses their usual tool first, then ours, but on **different** notices. Otherwise they would already know the answers the second time. The notices swap from person to person.

| Person | First: usual tool (scan) | Then: our page |
|---|---|---|
| P1, P3 | `notice-1-scan.pdf`, `table-1-scan.pdf` | `notice-2-our-page.html`, `table-2-our-page.html` |
| P2 | `notice-2-scan.pdf`, `table-2-scan.pdf` | `notice-1-our-page.html`, `table-1-our-page.html` |
| Everyone, last | | `warning-our-page.html` |

"Usual tool" means whatever they would really do with a scanned PDF: screen-reader OCR, Google Lens, Be My Eyes, asking a person. If they would give up, that is the result. Write it down.

## Questions to ask
Ask one at a time. Start the clock when you finish the question, stop at the answer or after 4 minutes. Do not help.

| Code | Files | Question | Right answer |
|---|---|---|---|
| N1a | notice-1 | What is the last date, and until what time? | 30 December 2026, 5:00 PM |
| N1b | notice-1 | Who is this for? | 1st and 2nd year batch students of the STS-2024 studentship |
| N1c | notice-1 | What do they have to send in? | Their interim report, on the online portal |
| N2a | notice-2 | What is the last date? | 31 December 2026 |
| N2b | notice-2 | Who can send comments? | The public and organisations |
| N2c | notice-2 | How must the comments be sent? | By e-mail to cw2section-mwcd@gov.in, in PDF and MS Word |
| T1 | table-1 | On which day, and at what time, is the Science exam? | Thursday 20 July 2023, 10:30 AM to 1:30 PM |
| T2 | table-2 | What is the launch date of "IPS Centre Final 2024"? | 25 July 2024 |
| W1 | warning | How much is the late fee? | Rs. 2000 per candidate, on top of the normal fee |
| W2 | warning | Did the page tell you that something is doubtful? What, and what would you do now? | The label "Normal fee" on the late-fee row. Any answer that means "check it with someone or at the source" |

These answers were read from the scans. Check them yourself once before the first session.

## After the tasks (5 minutes)
Ask in these words, and write the answer in their words:
- What was hard on our page?
- Was there anything you did not trust?
- What would you change first?
- With which of the two would you read your next scanned notice? Why?

Do not ask "did you like it?". It only brings polite answers.

## Writing it down
One line per question in `sessions.csv`. `result` is `right`, `wrong`, `gave up` or `helped`. `python summary.py` counts them.
Record **no** names, phone numbers, e-mail addresses or voices. Use P1, P2, P3.

## Consent text (read aloud)
> We are testing a web page, not you. You will try to find a few facts in public notices, about 40 minutes in all. I will write down your answers, the time they took and your comments. I will not record your name or your voice. We want to publish the results and short quotes, without your name, in a hackathon entry. You can stop at any time without giving a reason, and ask me to delete your answers until 28 December, noon. Is that all right? May I publish quotes without your name?

## Message to find people (send it yourself)
> Hello. We are building a free tool that turns scanned notices (exam circulars, fee notices) into a page that a screen reader can read. We are looking for 2 or 3 people who use a screen reader every day and could try it for about 40 minutes on 26 or 27 December, by phone or video call, on their own phone or computer. We will ask you to find dates and fees in public notices. No personal papers are needed and no name is published. We want to hear what does not work. Can you help, or do you know someone who could?

Places to ask: the disability cell (Enabling Unit) of your college, a local branch of the National Association for the Blind, screen-reader user groups.

## Rules for reporting
- Report every session, also the bad ones, and every task where our page was slower or wrong.
- Say how many people took part and that they were not chosen at random.
- Quotes only with permission.
- If nobody could be found, say exactly that in the write-up.
