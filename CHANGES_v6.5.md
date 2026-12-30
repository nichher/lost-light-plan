# Version 6.5: what changed since 6.4 (27 December 2026)

**Version 6.4 was public, so its mistakes are named here openly.** Reason for this version: our own checker, Kitty (an AI, who wrote neither the rules nor the programs), attacked the posted plan and rules in two parts on 26 December and called them not ready to be frozen. Asked for by: Kitty (all points marked K); points marked S we found ourselves while mending. No scan or picture of a plate of the list was asked for. **The list of pairs (`90a59220...`), the match rule, the checks before the viewers, the error share 0.0075, the numbers 3.00 / 4.74 / 6.30 and the number and kinds of hidden flashes are unchanged.** No rule was made easier. Those that became stricter are marked **stricter**.

## What we had said wrongly
1. **"No image and no measurement of any plate on the list has been opened"** (plan). Too strong (K). In early practice we asked for small squares of other plates and no longer know all of them; some could be on the list. The rules said so, the plan did not. While completing the list of what we had seen we found a second exception (S): on 24 December another search of ours downloaded Harvard's ready-made brightness lists of two known stars and of the six comparison stars picked near them — nine lists of eight stars — which very probably cover plates of this list. They were sealed; only counts were read (how many exposures in the plate records cover each star, and 5 and 1 comparison stars) and no brightness was looked at. Both exceptions now stand in the plan, with what follows for a survivor in each case: a survivor in a recorded small square on one of its own plates, or within 45 arcseconds of any of the eight stars, cannot count for "found" and stays in the limit; no pair is taken out for the lists (**stricter**).
2. **"Whole nights", "chance of found", false rates: many tables were for an old list** (K). 6.4 said so in words but still printed them. All are made again with the final 2,100 pairs (points 16 and 17).
3. **"An error of the limit L shifts the band and does not multiply X"** (K): not true in general. Corrected in appendix A.
4. **"The search sets the pace"** (K): the line does. The same paragraph gave two heat ceilings, one after the other. Now there is one.
5. **"At the planting the program compares each posted value"** (K): it compared them only with files on our own machine. It does now what was said (point 8).
6. **The plan called its rules "fixed" and "fixed in advance"** although they could still change, and its short forms were not always the rules (K). Corrected; the plan now says that the rules count.
7. **"The same checks in the same order for real, shifted and planted matches"** (K): not true for the other nights and the last checks. The plan now says where they differ and that each difference works against "found".

## Seed and programs
8. **Public values are checked at the planting** (K, **stricter**). New `freezevalues.py`: a person saves the freeze entry and the answers entry from the public page; `hide.py` compares every value with them and works out the dates and rounds a second time. `hide.py post` never writes over `posted.json`.
9. **The hash of the worked example** (K). Kitty got `7b656674...`, we had printed `4fd209c9...`. Tested: ours was not out of date. With numpy 2.4.6 on our server it comes out. But it depends on the processor: with some of its newest instructions switched off, the same numpy gives `1014c327...`. All draws are the same; only last decimals differ (by at most 5 in 10^16). On another computer the planting could have stopped for no reason. Now the planted plan is kept and hashed in whole numbers, and appendix B defines the text byte by byte. New hash: `acab6fbe40368a925f40c179b06e32e742e35162b89665c6ede097d10847b736`. It came out in 7 of 7 tries: numpy 1.26.4 and 2.4.6, two processors, new instructions on and off, and a second time from the words of appendix B alone. *This changes planted values by less than one millionth of a magnitude.*
10. **The secret has one form only** (K, **stricter**): 64 small hexadecimal characters. `hide.py commit` took other lengths and capitals; such a secret would have been refused later and replaced by zeros.
11. **`CODE_SHA256` can be made again by anybody** (K). Order by file name; `freeze.py` is public; the rules, the plan and the list of what we had seen are in it; every file in it is public. What we hold back is in `WITHHELD.md` with a reason. The 15 programs with our own folder names are public, without these names.
12. **`guard.py`** (K, **stricter**): it opens the plates only with a full copy of the freeze entry, signed by the person who saved it, and not before the run start. A file with only a hash in it was enough before. Part 9 now describes it.
13. **`numpy==2.4.6` and `py_ecc==8.0.0`** are in `requirements.txt` (S). They were named in the rules but not there.

## Statistic
14. **W and p by weights** are written out exactly (K): one ratio of two counts, its error, the two factors, the formula with its floor. It is said that the formula treats pairs as independent, that they are not, and why it is used all the same.
15. **999 or 599 shifts** (K): why the choice by the number of pictures does not raise the false rate (at most 4 in 600 under the stated condition), and the simulated rate of exactly those lists: W = 1 everywhere: largest 0.67% (95% end 0.71%; 2,100 pairs, 3 times the expected chance matches); W of the plan: largest 0.00% (95% end 0.00%; 2,100 pairs, 4 times the expected chance matches).
16. **False rate, made again** with the final list (K): `null65.txt`, 196 settings with 160,000 lists each, mark fixed before (`SPEC65.txt`; that text says 320,000 lists by a slip of arithmetic, the program and seeds that were hashed with it make 160,000). W is not cut at 1.177 any more; the cut version is run beside it. Largest line without unseen excess: 0.31% (95% end 0.34%) with the W of the plan, 0.70% (0.73%) with W = 1. The mark (0.75%) was met.
17. **All tables of "found"** made again with the final list (K). Sharp / round / star-like, 2,100 pairs, slope 0.43, a third real: 52 / 17 / 5 (6.4 printed 58 / 19 / 6 in one table; its text said 51 / 17 / 6, from a smaller run with the final list, which stays). The false "found" by rare flarers, if they are as common as we assume, is up to 3.9% (6.4 said 3.2%).
18. **One object on several pairs** (K): what happens when the first pair leaves is now defined: the repeat never comes in for it. While writing this down we found a fault (S): a pair with a repeat and a second object stayed in the count with the repeat alone when the second object left. Mended (**stricter**).
19. **Units of `shifts.csv`** are written down (K), and one sentence is corrected (S): the shifts of two-station pairs do not grow with the pixel size.

## Limit
20. **Brightness error in X5: 0.3 magnitudes instead of 0.1** (K, **stricter**). The colour step of 0.2 is assumed, not measured, and colour errors are "some tenths". The lowest X5 at slope 0.30 with 2,100 pairs falls from 11.5 to 10.5 on average; the chance to rule out a third there stays at about 99 in 100, but falls from 56 / 79 to 48 / 73 in 100 if rare flarers exist as we assume them. Tested on a sixth invented sky: mark met (X5 at or below the truth in 97.0% of 18,000 cases, worst line 96.4%).
21. **X5 can be worked out from appendix A alone** (K): sizes, order and kind of all draws, and an example. `test_limit_text.py` does it without our program and gets the same numbers.
22. **Chance errors of the area, of the found shares and of W** (K): the first two are in X5, because pairs are drawn again; shown with numbers. W does not enter X at all.
23. **Missing exposure times** (K): the stand-in of 1.3 x shared time is used for none of the 2,100 pairs.
24. **The repair of the brightness scale** (K) was never tested on plates that had no part in it, and an overshoot would not show. Now said.

## Checks of survivors
25. **The day before and the day after are asked at every site** (K, **stricter**), not only in New Mexico. An asteroid on a pair dated wrong by more than a day is still not excluded; that sentence is now printed with every survivor that counts.

## Freeze, dates, disclosure
26. **The freeze is one thing** (K): the freeze entry, with the time of its host. The registration comes before it. Days are counted from the UTC day after the entry. A worked example with both on different days is in part 6.
27. **One list of what the freeze entry holds** (K): part 9, and nowhere else. New in it: the exact commands, the record of the gate, the commit, the registration.
28. **A shortest time for comments** (K, **stricter**): 72 hours without any change before the registration, and the invited reviewers have commented or 7 days have passed. 6.4 had none.
29. **`DISCLOSURE.md` is complete as far as our logs and programs reach, plus our word that nothing else was opened** (K) — it is not a proof, and its first paragraph says where it stops — our private searches included, and is public before the registration, not only at the freeze. No plate of Heidelberg B is named in any record of a download, so Harvard's share stays 0.0075.
30. **If ResearchHub is down** (K): what counts as down, and an issue at GitHub instead of a commit, because anybody can set the date of a commit.
31. **The second hidden practice was cancelled** (Nick, 26 December). 6.4 left open "any later practice"; there will be none before the freeze.

## Still open, and said so
- **The gate must be run again** on the laptop with the changed programs. Until then `CODE_SHA256.draft` is a draft.
- **The secret does not exist yet.** Kitty makes it after the registration.
- How the checksum is registered with the contest: asked, not answered.
- The viewers were tested once, on used plates. No independent test of them is planned.
- That nothing else was opened, and that the saved freeze entry is the public one, is our word.
- Kitty has not yet checked version 6.5.
