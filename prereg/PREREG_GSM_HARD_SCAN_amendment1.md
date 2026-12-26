# GSM-Hard scan, amendment 1: how the 168 verdicts are given

Written 2026-12-26 10:04 (IST), before any of the 168 verdicts was given.

This amends the two registrations of the GSM-Hard scan (Screens A and B, 7 September 2026) and `VERDICT_RUBRIC.md`. Everything that it doesn't name stands as written.

## The scan in short

- **Screen A** flags a problem if a number of four or more digits in its question doesn't occur in the program that computes its label. **Screen B** flags one if such a number occurs more often in the question than in the program. Both ran on all 1,319 problems on 7 September.
- **To judge by hand,** drawn on the same day: 20 problems that A flags, 20 that A doesn't flag, 20 that only B flags, 100 that neither flags, and 8 repeats. That makes 168 items.
- **The combined rate** of wrong labels is the share of `defect` in three groups (flagged by A, only by B, by neither), weighted by the groups' sizes.

The verdicts were never given. P7, P13 and P14 judged GSM-Hard's labels only where a checker contradicts them. This sample can say how often a label is wrong over the whole benchmark.

## S1. The files and their dates

Until now they were only on the author's computer. The hashes are of the text with LF line ends.

| File | Date in the file | Public | SHA-256 |
| --- | --- | --- | --- |
| `VERDICT_RUBRIC.md` | 31 Aug 2026 | now, unchanged | `38bcf23f1f8c9f12aa258a53cfe8040ffa6ec786f8028104f5cbe30b50c56fe9` |
| `MASKING_STATEMENT.md` | 31 Aug 2026 | now, unchanged | `866a673a3a414c35f0f3fcb6a26ad601ead16a1ef19473cda2f7ec8e3d878a5f` |
| `PREREG_GSM_HARD_SCAN.md` (Screen A) | 7 Sep 2026, 22:10:51 UTC | later | `b18b6ef90e7173e9b68ef1d584f3e677caa0df36803ad8942f9950e625fdc040` |
| `PREREG_GSM_HARD_SCAN_B.md` (Screen B) | 7 Sep 2026, 22:15:20 UTC | later | `80933bc485b1680707c11e4e9f776e56a307d9b42cf6bf99cf97492f506f5e20` |

- The dates in the files are the author's own. By the clock of his computer, the files were last changed on 7 September 2026: the first two at 22:09 UTC, the other two at 22:15 UTC, when the notebook had added the outcome and the amendments.
- Screen A's registration is also in a local git repository that was never public, without the outcome: commit `38d6cbf`, 7 September 2026, 22:12:01 UTC. The outcome in the file is from 22:15:20 UTC.
- Screen B was written after Screen A's outcome was known. Its file says so.
- The rubric and the masking statement speak of 80 items. An amendment to Screen B's registration raised the sample to 168.

## S2. How a verdict is given

- **On a page.** `scan_rate.py` shows one item at a time: the question, the published answer and an exact calculator. On request it shows the question as it was before its numbers were changed (rubric, section 5). It doesn't show the program, the item's old id, its group, or that some items come twice.
- **Order.** Packet A, then packet B, each in its registered order.
- **Choices.** The rubric's six reasons. Each stands for its verdict.
- **More than one reason for `defect`.** The first one in the rubric's table counts: another number, then a broken condition, then an impossible result. The verdict is the same.
- **Notes.** The page asks for one with `gold_wrong_quantity` (the right answer), `gold_contradicts_stated_constraint` (what is broken), `question_multiple_readings` (both readings) and `question_underspecified` (what is missing).
- **Rater.** The author, alone, without searching. The scan's notebook planned AI-assisted judging. That is dropped: no AI gives, proposes or checks a verdict before the lock. An AI assistant (Claude) wrote the page and drafted this text.
- **One record.** `scan_choices.csv` holds every verdict with its time. When the sheet is complete, the page locks it. The sheet's SHA-256 goes in `prereg/README.md` before any verdict is joined with the groups.

## S3. What the author has seen since September

- He knows the results of P7, P13 and P14.
- He has judged 19 of the sample's 159 different problems before: 9 in P7's Phase 2, 4 in P13 and 6 in P14. The rule there was another one: an impossible result, such as −3 eggs, didn't make a label wrong.
- The packets mark 7 problems as seen before the judging, `gsm_hard/0002` among them. Two of the 7 are among the 19, so 24 problems are affected in all.
- On 25 December he saw how many GSM-Hard labels a program finds wrong when it works them out again from the question's numbers. He was also told that the program contradicts his verdict on one of the 19.
- These results are left out here, because a second person is still judging P14's items.
- He wrote both screens. The page hides the program that they read. But the original question can still give away what Screen B flags (masking statement, section 2).

## S4. What is reported

**As registered,** from cells 13, 14 and 19 of the scan's notebook:

- the verdicts by group, the rate for Screen A alone and the combined rate, with their intervals
- the two bounds of the rubric's section 8 for both rates. For the combined rate they now cover 100 problems instead of 20
- the combined rate without `gsm_hard/0002`
- the agreement on the 8 repeats
- the registered reading of the combined rate: benchmark auditing carries a paper (above 15%), a section (5% to 15%) or nothing (below 5%). Nothing follows from it any more, because the paper is about something else

**Added here,** with the same formulas:

- the combined rate with `ambiguous` counted as `defect`
- the combined rate for each reason for `defect`, and without impossible results (`gold_type_violation`). Only this last one can be set beside the verdicts of P7, P13 and P14
- the combined rate without the 24 problems of S3

**Two changes to how the cells are used:**

- They append their outcome to the two registrations. So they run on copies, and the outcome goes in `RESULTS.md`.
- Cell 19 asks to resolve disagreements on repeated items before a rate is given. After the lock no verdict changes. As in the cell, the original item counts and not its repeat, and each disagreement is listed.

If none of the 100 unflagged problems has a wrong label, their rate can still be up to 3.7% (Wilson, 95%).

## S5. More files that become public later

They show which labels the screens flagged, and a second person is still judging some of the same problems. The hashes are of the files as they are on the author's computer. He doesn't open the two key files before the lock.

| File | What it is | SHA-256 |
| --- | --- | --- |
| `scan_rate.py` | The page, with its 168 items | `2c2025da0cfe6baf90b9d88230025b1c30b72c8fe7102764f168dab60384942d` |
| `packetA_stratum_masked.jsonl` | Packet A, 40 items | `27c152667f8106a121757099ec8da48543cc89ba9c61d3aa3b051711555c7a35` |
| `packetB_stratum_masked.jsonl` | Packet B, 128 items | `382a6000a383f5fe985aedbbded8869f35de4dcc05fe08ce73b914f3ea417727` |
| `verification_key.json` | The groups of packet A | `821be079740a67412ad06270ac3be8c6912b07d0be8136431edcc3469a29ad5e` |
| `verification_key_B.json` | The groups of packet B | `d5e71241f3af891c207df829b499b1fd80c66ca0a4470fddc7c00f95f8f48a81` |
| `gsm_hard_scan.ipynb` | The scan and its analysis | `b3ed1758142510c420501456b75fe5a92693239b21e90ad505051df06192ad10` |

If the page needs a fix, `prereg/README.md` says so.

## S6. Schedule

About 3 hours of the author's time, no GPU and no API calls. Lock by 31 December 2026. If there is no lock by 7 January 2027, the paper says that the sample was drawn and never judged.

## Decision (the author, 26 Dec 2026)

- [x] The 168 verdicts are given after all.
