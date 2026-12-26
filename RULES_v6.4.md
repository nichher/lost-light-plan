# Rules for the contest search, VERSION 6.4 (posted with the plan on 26 December 2026; not frozen)

*This is the appendix of the plan. It is version 6.3 with the changes listed in `CHANGES_v6.4.md`. It may still change until the sample's checksum is registered with the contest (part 9); every change is posted with its date and reason. At that registration everything freezes. Until then no plate of the list is opened or downloaded.*

**What this can and cannot do, first.** Say a third of the marks that Villarroel's group counts on old Palomar plates were real flashes, and flashes get more common towards fainter light at the slope we think likely (0.43). **Whether we would find them depends mostly on our two viewers, and in a rehearsal they let only half of the planted flashes pass** (30 of 60; sharp ones 16 of 19, round ones 9 of 21, those like star images 5 of 20). So with 2,100 pairs we would find sharp flashes in 51% of cases, round ones in 17%, star-like ones in 6% (part 3). **If nothing is found, we cannot rule out a third at this slope.** That holds for any number of pairs, so nobody should expect it from this test. At a flatter slope (0.30) a third can be ruled out: the lowest 5% end of the expected finds is about 12 on average, and 3.00 is needed with no survivor, 4.74 with one, 6.30 with two. It would work in about 99 of 100 tries (97 to 100 if our estimate of the exposure is off by its error of 17%). Nobody has measured the slope, so every chance below names it. *Every number here that depends on the viewers is provisional: it is estimated from the practice so far,* which is the rehearsal of 24 December on plates we had already used (part 2). A hidden practice that was to decide how spots are judged ended void on 25 December through a mistake of ours in its list of pairs; nothing in it was judged. **A second hidden practice is not a condition of this plan any more** (decision of Nick, 26 December, the day of posting): spots are judged by the two viewers of the rehearsal with the rule sheet `VIEWER_RULE.txt`. If we do any later practice, it uses only plates that were used before, and it is posted with its result before the freeze. If it changes a rule or a number, that is a posted change like any other (part 9).
If the test succeeds, we say "light in the sky that we cannot explain". Never more: not an object in orbit, not a satellite, not anything else. A star nobody has listed that flared on that one night would look the same. VW Hydri, a star that flares up every month, was in our practice results on both plates. A star list and two other nights told us what it was. The next one may be in no list. **Our small error share (0.0075) covers chance matches only, and lasting objects that show on 1 other night in 20 or more. It does not cover rarer flarers.** If the sky held 10 of them per 600 pairs, in no list and each showing on 1 night in 50, a false "found" would come out in up to 3% of cases.

**Question.** Were there short flashes of light in the sky before Sputnik (4 October 1957)? Harvard often exposed two photographic plates of the same sky at the same moment with two cameras. A real flash is on both plates. A flaw in a plate is on one.

**What we search.** The 2,100 pairs of `run_order.csv`, 1945 to 1953, 4,200 plates, each in one pair only. They were chosen from plate records only (`plan_pairs.py`). SHA-256 of the list: `90a5922077526fafe2581867452d17b9ec7639179b251349f177237854951278`. *How the list came about:* every pair of the archive that fits the rule was ranked by field and depth, and pairs were taken from the top as long as neither plate had been used before. A first list of 6,205 pairs held plates that we had asked for as "other nights" in practice. So all 2,551 plates that count as touched were struck out and the walk was done again: 5,466 pairs, the first 600 unchanged.
**Pairs struck for their records** (25 December, `records_rule.py`; plate records only, no picture). A check of the archive's records, made late but before anything was posted or opened, found that some are wrong. Several New Mexico cameras carry dates one day off. A few plates have local midnight as a placeholder time. Some were made for focus or polar adjustment. And the archive never matched some scans to the stars. Two plates that were really exposed on different nights cannot hold the same flash. So every one of the 5,466 pairs went through one fixed rule. A pair is struck, for the first reason that fits:

| reason | of the 2,100 | of 5,466 |
|---|---|---|
| a time that is local midnight to the second, or in daylight | 8 | 18 |
| class of a plate: focus, soft focus, polar adjustment, multiple, trailed, prism or grating by Harvard's own table, or a code that table does not explain; or not exactly one exposure | 16 | 84 |
| a plate that the archive never matched to the stars | 285 | 566 |
| the two dates need different corrections, by the order of the plate numbers in each camera | 3 | 7 |
| a plate begins before the one before it in its camera ended | 30 | 53 |
| a date is unclear or cannot be tested | 23 | 50 |
| **together** | **365** | **778** |

- *One exception, literal in the program:* both plates are unclear because their cameras step back from the same recorded night to the same recorded night, and both stand on the same side of that step. Then both dates are wrong in the same way or not at all, and the pair is still simultaneous.
- The others keep their order. The free places at the end were filled from pairs 2,101 to 2,523 of the old row by the same rule. 467 of the old first 600 are in the new first 600. **A struck pair never counts later, and its plates stay closed.** `struck.csv` names every one with its reason. 4,688 pairs are usable in all.
- *Never matched to the stars:* why strike them? Their field centre is unchecked. And our own fit to the stars did far worse on them: of 446 plates that we had searched before, 15 were of this kind, and the fit worked for 17% of their spots (middle plate) against 62% on the others (`unsolved_seen.txt`). **Our first reason did not hold up.** We had looked at one such plate outside our list and found a double exposure of two nights, recorded as one. Then 12 more were looked at: all single exposures, none double (95%: at most 22%). So the first was not typical. The cut stays for the reason given here, **and it costs real plates**: it takes most of the struck pairs.
- *How good is the rule for dates?* On four Bloemfontein cameras, where numbers run regularly, it called 3 of 12,025 plates wrong (0.02%). On New Mexico plates outside our list, Mars and bright asteroids show the true day. **The rule is version 2:** the first version was wrong on two plates and was changed after that was seen (`records/DATE_RULE_v2.txt`). Then a fresh test on 35 other plates, chosen beforehand (the mark for failing was named after the first 2 results had been seen): 17 could be decided, 17 were right (9 of 9 "one day early", 5 of 5 "ok", 3 of 3 "time clash"). That still allows up to 16% wrong (95%), for "ok" alone up to 45%. The nine early plates come from only 4 periods; six of them are one asteroid in August 1953. "Late" and "unclear" were not tested, and only one day either way was looked at. **"Ok" means: no contradiction in the numbering. It is not a proven date.** **What it cannot see:** a whole night dated wrong in every camera of a site.
- *Other faults of the records:* in a sample of 50 Harvard plates, with equal shares for each camera, something in the record was wrong or missing on 10. This is **not** the rate in our plan, which has other shares and has the strikes above behind it.
- *What stays although the day may be wrong:* 16 pairs of the 2,100 (8 with both dates one day early, 8 by the exception; `stays_doubt.csv`). They are still simultaneous; part 2 says what is asked about them. 44 plates have no class in the record. They stay.
- *Trailed stars:* the class in the record does not always say it (ka02572, kb01337). **No plate is refused for it.** A test that refused such plates stood in version 6.2; on opened plates it did not catch ka02572, the plate it was made for, and an ordinary plate came closer to its limits. So it was dropped. On ka02572 the star images are round, and only the brightest stars have a faint straight tail on one side. What we do instead is one question for every survivor (part 2, "Faint lines"). A plate whose stars are drawn out as a whole is no danger here: planted flashes get the same motion, so what is lost there is measured. The search saves a number for tails (`trail2.py`); nothing depends on it and it is not printed. On 19 opened plates it did not separate ka02572 clearly enough from ordinary plates, by a criterion fixed before.
- Expected flashes fall by 7% for 2,100 pairs. The model behind this number does not know that never-solved plates do badly, so the true loss is smaller.
The program refuses all their plates until the freeze (part 9). Up to four pairs run at once. A pair that fails is tried three times and then stays in the list with zero weight. Why the program refused it (no usable depth or common area, too few clean stars for the widths, star list) stands in `failed.txt`; other errors stand there by their kind only, and their full text is sealed. In the seen pairs 13 of 179 failed (7%); that is taken off in every number below.

**How many pairs count is a rule, not a choice.** Two names: **N planned = 2,100**; **N done** = the pairs that count in the end. Below, "N" is N done.
- N done is always an unbroken row from the first pair of the list on. At least 600 (Nick decided both numbers on 24 December). Fewer: no result under this plan, neither "found" nor "ruled out".
- **Never more than planned.** When 2,100 are done, the search stops. More pairs would be harm: with all 4,688 "found" gets less likely (part 3).
- **At the deadline** (24:00 UTC of the last search day, part 9) no pair starts any more. A pair whose search is running then may finish, and counts if it does. A pair that would need another try does not get one. A pair given up after three tries counts as done. The row ends at the first pair that is neither; everything after it does not count, even if it is finished.
- `later.py ... fixn` is run once, after the search program has ended. It reads file names only (`test_fixn.py`, 17 cases). N is posted before anything is viewed.
- *Does the clock bring in a choice?* The order is fixed beforehand. How long a pair takes depends on the size of its scans and the number of its stars, not on a find. So N is a number that knows nothing of the results, and the false rate holds for it if it holds for every size. That is why part 3 tests six sizes from 600 to 2,100.
- **Until N is posted nobody looks at any find, count or picture.** During the run only two numbers are shown: pairs done and pairs given up. The file with seconds and bytes of each pair (`runlog.csv`) stays closed until the main answers are hashed, because the time of a search could hint at how full it was. Everything else is encrypted. The key lies on the machine that searches (part 6 says what that is worth).
- *Why 2,100?* Nick chose it on 24 December as insurance, before the viewers were tested. The tables of part 3 give no strong reason for or against it: between 1,200 and 2,100 pairs the chances differ by less than what we do not know about the viewers. The limit is a little better with 2,100, and the result does not come later (part 9).
- Pairs after the goal may be searched later as a separate list, only after this result is posted, and labelled as not part of the test.

## 1. A candidate
A new star-like spot at the same place on both plates:
- 2.5 times the local noise or more; at least 0.3 magnitudes brighter than the depth of each plate (depth = the faintest quarter-magnitude step in which at least half of the listed stars are found, appendix A); 0.4 to 1.7 times the size of a normal star of that plate; length to width at most 2, or at most the value that 95% of the plate's own stars stay below, whichever is larger;
- no listed star within 45 arcsec, down to 1.5 magnitudes fainter than the depth. If our star list ends too early for that, the limit is moved to the brighter side;
- **the two places agree within 30 arcsec.** It was chosen by the best chance to find "a third of the marks real" at slope 0.43, from planted flashes and shifted matches (`choose_rule.py`, `power.py`). The old 15 arcsec kept 66% of the short flashes at this step, 30 arcsec keeps 94%.

*When it was chosen.* From our work log (`progress.md`, UTC):
> 2026-12-24T00:55:41Z MATCH RULE CHOSEN = fixed 2 (30 arcsec x pixel factor), by the lead's criterion, from open planted flashes and shifted matches of 8 practice pairs only (choose_rule.py, power.py, power.txt). lap1/lap2 NOT yet opened at this time.
> 2026-12-24T00:56:17Z OPENING lap1/lap2 (sha256 checked bfc12c39, 8a980af0) into ../lap_open; first look at any T062-T240 result

The two lines are 36 seconds apart and we wrote both ourselves, so this is a statement, not a proof. One more thing: the comparison script also printed how many true matches each rule left in the 8 practice pairs. It was 3 for all four rules (the known asteroids of T039). That does not prove that nothing was favoured: planted flashes and shifted matches of these 8 pairs *were* the criterion, so the kept shares in the table below are a little too good (the winner of a comparison always looks good). The log lines cover only the opening of T062 to T240. T001 to T061 had been seen long before.

*Why 30.* Plates follow the sky imperfectly, so stars make short trails. A flash marks only one moment of that trail. We measured the motion on both plates of 8 pairs: 0 to 153 arcsec, different in length on all and in direction on most.

*Distances that grow with the scan's pixel size* (factor 1, 1.25, 1.5 ... 3; always rounded up): 45 and 30 arcsec above, 40 (star light, galaxies), 180 (displaced star, 6 x 30), 120 around bright stars, and the shifts. *Fixed:* 120 arcsec for asteroids, the planet circles, the 5,000 km line. These sizes are all multiplied by the same factor of the pair, so 180 stays 6 x 30. Rounding up makes the match area up to 1.56 times larger than needed; true and shifted matches use the same step.

**Two New Mexico stations** (150 of the first 600 pairs, 465 of 2,100; 15.3 km apart). An object at a finite distance is seen from two sides. For each pair and place we compute the direction in which it must be displaced and the projected distance between the stations (7.4 to 15.3 km, middle 15.2). The second spot must lie within 30 arcsec (scaled) of a line that starts at the first place and is (projected distance / 5,000 km) long: 305 to 630 arcsec. So everything from 5,000 km to infinity is kept. Because of the 30 arcsec at the end of the line, objects down to about 4,550 to 4,770 km can still pass, on coarse scans down to about 4,000 km. Nearer ones are not searched. *Is the direction right?* `test_match.py` puts objects at 3,000 to 400,000 km above New Mexico, with its own formulas for the round Earth. All 24 cases come out right: found from 4,850 km up, not at 4,650 km or nearer, and not when the same displacement points the wrong way.

*What 30 arcsec keeps and costs*, whole numbers from the 9 used pairs searched after the brightness repair. They are not the pairs that chose the rule (`radius62.txt`; round and sharp flashes with both spots seen; chance matches left after the checks near by, in 999 shifts):

| | flashes | agree within 15 arcsec | within 30 | chance matches at 15 | at 30 |
|---|---|---|---|---|---|
| one site, fine scans (5 pairs) | 258 | 221 | **258** | 2 | **15** |
| two stations, coarse scans (3 pairs) | 122 | 76 | **117** | 4 | **7** |
| one site, coarse scans (1 pair) | 16 | 4 | **9** | 0 | 0 |

All two-station pairs have coarse scans, so these numbers cannot tell the two reasons apart.

## 2. Checks. The same list and order for true, shifted and planted matches
> **"Seen on another night" has one meaning everywhere in these rules** (own plates, archive, all nights; true, shifted, planted). A night is a plate taken **more than 3 days** away; two plates of one night count once. (3, not 2 as before: if the date of the candidate is one day early and that of another plate one day late, one and the same night looks like two nights up to 2.5 days apart.) The night shows the candidate if there is a spot **within 15 arcsec (scaled) of the candidate's own place on its own plate, and of like brightness (within 1.5 magnitudes)**, found by the same detection as in the search (2.5 times the noise). Size and shape are not asked. The night is **usable** if a listed star as faint as the candidate, or fainter, is found at its place there (on our own plates: if the measured depth of the plate reaches it). Both halves of a match are asked, each at its own place; one of them is enough. For two stations the two places can lie 305 to 630 arcsec apart. A star shows up at one of them; a near object at neither on another night.
> *"Undecided" has this one meaning only.* A survivor that later gets fewer than 95 nights in the step "all nights" is called **"too few nights"**, not undecided.
>
> **Order of the labels** (the first that fits counts):
> 1. two or more nights show it: **lasting object**, out, however few nights there are;
> 2. fewer than 10 usable nights: **undecided**, also if one night shows it;
> 3. exactly one night shows it: **Once**;
> 4. none: **Never**.
>
> "Usable" is worked out in two ways, and we say so: on our own plates from the measured depth, in the archive from listed stars found in the cut-out. A spot up to 1.5 magnitudes fainter than the candidate would count as "seen", but a usable night need not reach that deep. So a fading object can be missed.

1. **Near by, no lookup** (distances x pixel factor):
   - *glow:* a star of magnitude 7 or brighter (Hipparcos) within 120 arcsec that is at most 1.5 magnitudes fainter than the spot;
   - *displaced star:* a listed star within 180 arcsec, of like brightness (1.3 magnitudes; up to 3 more on one side for red stars), that has **no image of its own** within 30 arcsec of its place. Then the spot is taken for that star;
   - *galaxy or cluster* (NGC/IC list) within 40 arcsec, or within 15 arcsec x its size in arcmin.
   Fast stars are put at their place in that year, also those for which Gaia has no motion.
   *The hole between the distances:* a listed star 45 to 180 arcsec away that **does** show its own image does not explain a spot, whatever its brightness. A variable star is asked within 30 arcsec, the summed star light within 40. So a known star 45 to 180 arcsec away never removes a candidate if it stands at its own place. That is meant: it is another object. What could hide there is a second image, and check "second images" looks out to 600 arcsec.
2. Other nights from our own plates: up to 20, nearest in time first.
3. **Lookups.** Which lists: Gaia DR3 (G below 18, summed light within 40 arcsec at most 0.8 magnitudes fainter than the spot); variables marked in Gaia DR3, and VSX as it stands on VizieR on the day (date is logged), within 30 arcsec, if the star can come within 2.5 magnitudes of the spot; planets and the Moon by our own computation (120 to 900 arcsec, Moon 2 degrees); asteroids and comets of SkyBoT within 120 arcsec and **brighter than the depth + 1.2 magnitudes**. A failed lookup is repeated. After 24 hours without SkyBoT our table from JPL decides. It holds all asteroids that can reach magnitude 14.2; 4 of the 2,100 pairs are deeper than that by the depth + 1.2 rule, by up to 0.6 magnitudes. *Second look for true survivors, with "all nights":* JPL's own service names every asteroid and comet within 20 arcmin, and JPL Horizons gives its place and the 3-sigma of that place (`horizons.py`), with no fixed brightness: up to the depth + 2.5. One within 120 arcsec + 3 sigma and brighter than the depth + 1.2: the survivor cannot count for "found", but stays in the limit. No answer from JPL: no "found".
   **Jackets and glass** (`jackets.py`). For every survivor that would count for "found", the photos of the paper jacket and of the writing on the glass of both plates are read, after its pictures are opened and before the final word: night, start, end, minutes, a second plate number, "trail". Another night, times with which the shutters were not open together, or a second exposure: it **cannot count for "found"** and stays in the limit. What is illegible is reported as illegible and takes nothing out. As long as one is unread, nothing is called found. By the records 71% of the 4,200 plates have a photo of the jacket, 98% one of the glass, 33 plates have neither; that is printed with the survivor. (ai40302 has a second exposure four days later, of another field; only jacket and glass say so.)
   **Faint lines** (`tails.py`), the last question, after jackets and glass. If a telescope stops following the sky while its shutter is open, every bright star draws a faint straight tail. For every survivor that would still count for "found" we cut a square of 1 degree around the place out of the scan of each plate (the scans are asked for again) and ask: *does a straight faint line run from a brighter star to this place or through it?* It also counts if the star lies outside the picture. **Yes on either plate, or "unclear": the survivor cannot count for "found".** It stays in the limit. As long as one picture has no answer, nothing is called found. So this question can only work against us. It is asked by somebody who knows that this is a survivor, and it has no measured error rate; both are accepted because of that direction. A real flash that lies on such a line by chance is lost for "found".
   **Every true survivor on any New Mexico pair is also asked for the day before and the day after the recorded one**, at JPL and at SkyBoT, because some dates there are one day wrong. A body on any of the three days: the survivor cannot count for "found", but stays in the limit. *What it costs:* a real flash that happens to lie near the place an asteroid had on one of the wrong days is lost for "found". The chance is below 1 in 10,000 for each day, so below 3 in 10,000. Nothing is taken off the exposure, because the limit keeps the survivor.
    Why: in our own years, for 1948, SkyBoT puts (17) Thetis 16 arcsec from JPL's place (Ceres, Vesta and Eros 1 to 2).
**Second images of bright stars** (new, `knock.py`; comes with check 1, before the viewers). Two cameras on one mount share a knock. Then every bright star gets a faint second image at the same offset, on both plates, and our rule alone would take it for a flash. The check looks at one plate alone, so it is the same for true, shifted and planted matches:
   - For every star within 10 arcmin that is at least 1 magnitude brighter than the spot: offset and step in brightness from that star to the spot. The up to 60 brightest other stars whose copy would still be 0.5 magnitudes above the depth are asked: do they have a spot at the *same* offset (within 15 arcsec, scaled) with the same step (within 1 magnitude)? The same count for 24 offsets of the same length in other directions, evenly spread, gives the rate by luck.
   - At least 3 others, at least 15% of those tried, and a score below 0.001: **second image, the match is out**, whichever of the two plates shows it. The *score* is the binomial number for that count and that rate, times the number of bright stars tried. **It is a threshold, not a probability:** 24 control directions can never show a chance smaller than 1 in 25. We tried to ask also that the true offset beats all 24 (`knock2.txt`). It catches fewer invented knocks (341 of 367 instead of 366 at 80% of the copies, 305 of 396 instead of 362 at 45%, 2 magnitudes fainter) and changes nothing on real spots. So we did not take it: here a missed knock is the danger.
   - Fewer than 8 others bright enough to try: **"not tested"**. This is not a pass. If neither plate could be tested, and the two cameras stood at one site, the survivor **cannot count for "found"**; it stays in the limit. No star near, or a test without a repeat on one of the plates, is enough to go on.
   - Tried on 18 used plates, the same on which the cut values were set, so these are not independent tests, and spots of one plate hang together: 0 in 585 says no more than about 0 in 18 plates. Of 2,201 real spots 1,348 had no star near and 268 could not be tested; of the 585 that were tested, 0 were called second images. None of 1,484 planted flashes was lost. Invented knocks: 579 of 580 caught if 80% of the copies are found, 546 of 591 if only 45% are. Limits: offsets above 10 arcmin, and streaks, are not covered; the invented knocks copy every star, a real one may do so less cleanly. The numbers 15% and 0.001 were set on these same plates.
   - *Which pairs may share a mount?* The archive does not say it. From how steadily the two pointings agree, series by series: probably one mount in 24 of the 2,100 pairs, possible in 233, unknown in 14, no fixed link in 1,364; 465 stood at two stations. The check runs on all of them.
4. **By eye, both viewers.** Is there one compact spot in the middle? Not a scratch, line, halo or clump. Viewer one sees the first plate, viewer two the second. **Both must say yes**, or the match is out.
5. Other nights from the archive, for the true matches that both viewers passed, for hidden flashes, and for shifted matches by the rule *all or none* (part 3), until there are 10 usable nights, 3 within 30 days if they exist, at most 40 plates asked.

An **undecided** true match is never part of a "found", but it **counts as a survivor in the limit** (part 4). A shifted match that was not taken to the archive, or is undecided, counts as a hit. All three choices work against us. (*Fault repaired:* the program of version 4 dropped undecided matches from the tally. `test_later.py` now guards this.)

**The eye step is blind.** One picture shows one plate, turned at random, random name, and only 11 scan pixels around the middle; the rest is grey. In a test the two halves of a pair could still be matched in 4 of 29 cases (1 by luck), because a real object has the same size on both plates. That is why nobody sees both halves of any match.
- The rule for the viewers is fixed now: `VIEWER_RULE.txt`, the same page for both.
- True and shifted matches are mixed, up to 20,000 pictures, together with up to 300 ordinary spots matched in brightness, size and length.
- Ten pictures come twice to each viewer, turned differently. All answers about a spot must be yes. Fewer than 8 of 10 the same, or the same answer to every ordinary spot: that viewer is replaced once, before anything about any match is shown. If the new one fails too, nothing can be called "found". How often each viewer said yes to ordinary spots is printed.
- The two viewers are two people, or two separate AI sessions. Each gets only a folder with one half and the rule. They have no contact until both answer lists are hashed. We cannot prove that from outside; they state it with the result.
- **Rehearsal before the freeze.** Two separate Claude sessions, the same kind that will do the real viewing, each judged one half of 181 chance matches and 60 planted flashes from pairs we have already seen, with the rule sheet of the plan (`viewer_practice.py`, `viewer_practice.txt`). Both viewers together let **14 of 181 chance matches** pass (7.7%; 95%: 4.3 to 12.6%) and **30 of 60 flashes** (50%; 37 to 63%): sharp 16 of 19, round 9 of 21, star copies 5 of 20. Each viewer alone: 49 and 37 chance matches, 40 and 39 flashes. Pictures shown twice got the same answer 10 of 10 times from each; ordinary spots a yes in 12 of 35 and 7 of 26 cases. The answers were hashed before the key was opened, and they were scored once. **The loss of round and star-like flashes is far more than we had assumed (6%).** The tables in part 3 use the measured rates. **Every number that depends on the viewers is provisional: it is estimated from this rehearsal, the practice so far.** The hidden practice of 25 December, which was to decide whether spots are judged by a program or by viewers with another picture, ended void and decided nothing; no second one is required (first part). So spots are judged by two viewers with this picture and this rule sheet.
- The hash of the key is written before viewing, that of the answers before the key is opened.

## 3. The main test
We count **pairs**. **V**: pairs with a surviving Never match. **O**: pairs without one, but with a Once match. **One real object counts once** (`twins.py`): if the survivors of two pairs lie within 30 arcsec (scaled) of each other and the pairs are at most 3 days apart, only the first counts for "found"; both stay in the limit. If the pairs are further apart, each is already an "other night" for the other one. Shifted matches are not joined this way, which works against us. Own plates and archive are counted together, night by night: one here and one there make two.

**Chance.** We turn the sky of plate 2 by 999 fixed small amounts and match again; T(k) is the number of pairs with a hit in shift k. A hit is a shifted match that passed checks 1 to 4 and is Never, or undecided, or was not taken to the archive. One already seen on another night on our own plates is no hit. T(k) always runs over all pairs that count, and over the shifts in use (999 or 599). They are listed in `shifts.csv`: 4 to 12.5 arcmin long on fine scans, more on coarse ones, 20 to 57 arcmin for two stations, in random order of length and direction. Only places are used where plate 2 works after every shift; the limit uses the same smaller area.
W of a pair = open sky at the true place / open sky at the shifted places (5,000 random places; star gaps, edges and place checks). W is a measured number. Its error is the scatter when the 5,000 places are drawn again 400 times (0.5 to 1.4% in the 9 seen pairs); we use W plus two such errors.

- **p by rank.** For n = 3, 4 ... V: (1 + number of shifts with T(k) >= n) / (shifts + 1), times the product of the n largest W of the surviving pairs. The smallest of these counts, at most 1. **We have no proof that this is a fair p, because the W's are picked from the data. We use it only because the simulation below says its false rate is small enough.** W is never taken below 1.
- **p by weights.** h = shifts with a hit in the pair; m = h + 1 if the true match is a hit, m = h if not. Chance that the true one is a hit by luck: q = W m / (W m + shifts + 1 - m), never below W (1 + all h) / (shifts x pairs). p = exact chance of V or more pairs.
- **With fewer than 3 surviving pairs p is set to 1:** no "found".
- **The larger p counts.** We call it the chance of a *chance* match, nothing more.

**Is 0.75% kept?** (the statistic alone)
- *A bound, under a condition.* Say (1) no sky is lost at a shift (W = 1), **and** (2) the true sky is drawn like the shifted ones: same number of matches on average at every place, same ups and downs. Then the true sky is one more shift. p by rank is 0.0075 or less only if at most 6 of the 999 shifts do as well, so the chance is at most 7 in 1,000, **0.70%**, however the matches hang together. The larger p counts, so the second p can only lower it.
- *A gap we know: tails on a shared mount.* If two cameras on ONE mount stop following the sky together, both plates get the same tails at the same places. Pieces of a tail can then match at the true place and in no shift, so **the bound, and the 0.0075, do not cover them.** One mount is likely in 24 of the 2,100 pairs, possible in 233 and unknown in 14 (check "second images"). What stands against it: a drawn-out piece fails the shape limits, places close to a listed star are left out, the check for second images reaches 10 arcmin (the tails of ka02572 are at least about that long), both viewers must see one compact spot, and the question "Faint lines" for every survivor. How often such tails occur we do not know: we have seen one plate for certain. **In the limit nothing is taken off for this:** such a survivor makes the limit weaker, not stronger.
- *When the condition fails.* W corrects lost sky and nothing else. If chance matches are more frequent at the true place for another reason, no shift sees it, and the bound is gone. An excess of a few percent is enough to matter. *What we can say about it:* on the 9 seen pairs the number of sources at true places is higher than at shifted ones by 2.5% on average. That is less than W in every pair with more than 5 unlisted spots, so no excess is left after W. It is not proof that there is none: the error is several percent.
- *W of all 2,100 pairs.* In the real run W is **measured on every pair**, and that value plus two errors is used. Nothing is assumed there, and no pair is left out for its W. Only the simulation needs W beforehand: from plate records and star counts, by a line through the 9 pairs measured so far (`w2100.py`; scatter 0.03). Middle pair 1.09, 5 to 95% of the pairs 1.07 to 1.19. **It rests on 9 pairs** (measured: 1.04 to 1.18). For 94 of the 2,100 the line gives more than the largest measured value, 1.177. *In the simulation only* they get 1.177: a smaller W gives a larger false rate, so this is the careful side. The lines with W = 1 cover the case that the line is all wrong.
- *What was run* (`null62.py`, with the list of version 6.1, before 365 pairs were exchanged; W and the numbers of chance matches hardly change, and the runs span far more than that; settings, seeds and mark hashed before the first piece, `sims6.txt`): 600, 900, 1,200, 1,500, 1,800 and 2,100 pairs; 0.03 to 3 times the expected chance matches; shifts linked, or shifts, nights and cameras at once; true places with 1, 1.025, 1.05 and 1.10 times the matches that W expects; 480,000 lists for each of 144 settings. **Mark:** without excess, the 95% end of every line at most 0.75%. If one line misses it, the limit for p goes down until all hold; no line is run again with other seeds.

| false "found", largest line (95% end) | no excess | 1.025 | 1.05 | 1.10 |
|---|---|---|---|---|
| W of the plan | 0.30% (0.32%) | 0.33% (0.34%) | 0.35% (0.37%) | 0.41% (0.43%) |
| W = 1 everywhere | 0.66% (0.68%) | 0.74% (0.77%) | 0.83% (0.86%) | 1.03% (1.05%) |

- **The mark was met.** *If chance matches are more frequent at the true places and no shift sees it:* with the W of the plan every line keeps its 95% end at or below 0.75% at all tried values, up to 1.10. With W = 1 everywhere, the worst case, that holds only without any excess: at 1.025 it is broken in 1 of 72 lines, at 1.05 in 19. Beyond these values the 0.75% is not claimed.
- *Before this* (`null_w.txt`, 108 settings, 320,000 or 960,000 lists each, W 1.04 to 1.24): largest line 0.27% with W as in the plan, 0.68% with W = 1. One earlier run had 0.92% with W = 1, more than the bound allows. That was a fault of the simulation (two matches of one pair joined too early); it was mended and run again. Older runs with 3,000 lists a line had errors of 0.16 points. They cannot show that 0.75% is kept, and we no longer use them for that.
- What 0.75% is: a proof only under the condition above; otherwise a result of simulations with these settings.

**Four questions we took from faults found in other entries**
- *(a) Is every star list whole?* We ask Gaia for the number of stars in each of 96 sky cells with separate COUNT queries, for both lists (to magnitude 13.2, and 13.2 to 14.5) and per half magnitude (`gaia_counts.csv`, `gaia_counts_mag.csv`). A list is used only if the number of rows as they came agrees: exactly for the short list, within 3 for the long one (it is cut by sky cell). No duplicates are removed before counting. The row limit we send is 3,000,000; a reply with that many rows, or with exactly 50,000, is refused. The same check runs again for every pair before its search (`listcheck.py`). All 96 short lists were fetched on 24 December: 96 of 96 agree with the counts, the largest has 376,969 rows (the largest long one 1,167,884; the limit is 3,000,000). Of the long lists 27 were fetched, all agree. The 2,100 pairs need no others than these 2 x 96; each is checked again before use.
- *(b) Do whole nights and whole cameras hang together?* The 2,100 pairs come from 1,024 nights and 47 pairs of camera series. `null_nights.py` lets all pairs of one night, or of one camera pair, go up and down together, by 100% or 200%, 80,000 lists each: at most **0.60%** false (error 0.03 points) with W = 1, 0.28% with W = 1.11 (`null_nights.txt`). If bad nights add matches at the true places only, which shifts cannot see, it is at most 0.10%. Our shifts turn the whole sky of a plate at once, so they never mix pairs of one night. In the runs above, the factors of nights and cameras are drawn for the true sky by the same law as for the shifts.
- *(c) Is the sky the same at true and shifted places?* On 9 used pairs (`crowd.py`, `crowd.txt`): number of sources within 10 arcmin, shifted minus true: between -2.1% and +0.8% on fine scans, down to -10% on coarse ones, where a shift leads towards the plate edge. All pairs: -2.5%, scatter from pair to pair 3.8%. For the unlisted spots alone, the only ones that can match: fine scans -0.2 to +1.4%, coarse ones up to -7% (one pair with 5 spots: -35%). That edge loss is part of what W corrects (1.04 to 1.18 there). Sky background on 14 used plates (`skydiff.csv`): a shifted place differs from the true one by 0.17 to 0.29 times the grain in the middle on fine scans and 0.29 to 0.54 on two-station ones; in 1 of 40 cases by more than 0.6 to 2.9 times.
- *(d) Does any number rest on a single trial?* No. Found shares: 550 planted flashes per pair and 600 hidden ones, each with its spread. Tables of this part: 6,000 lists per number at slope 0.43 (error at most 0.65 points), 600 at 0.30 (at most 2). False rate: 40,000 to 80,000 lists.

**How many shifts.** Decided from counts **before the viewers see anything**: if all 999 shifts and the true matches together need more than 20,000 pictures, the first 599 shifts of the fixed list are used, everywhere. Expected: 2,700 pictures for 600 pairs, 8,600 for 2,100. The fall-back was simulated with four times the expected matches.
**Archive nights for shifted matches: all or none** (*changed from version 5*). Only shifts with 3 or more pairs after the viewers can matter. After the viewing and before the first archive request, the program counts the shifted matches in these shifts. **At most 500: all of them go to the archive, exactly like the true ones. More than 500: none of them does, and each counts as a hit.** The count uses shifted matches only and is written down. Version 5 stopped in the middle of a list when 500 were used up. In how many lists of the simulation the limit of 500 is passed, for 600 / 1,500 / 2,100 pairs: viewers pass 5% or 10%: 0 / 0 / 0%; 20%: 0 / 0 / 0%; 40%: 0 / 5 / 100%; 70%: 0 / 100 / 100%. Where "none" applies, true and shifted matches are not treated alike, but only against us: a chance match that is really a lasting object drops out on the true side and stays on the shifted side. So the false rate can only get smaller, and "found" gets harder. "Found" with no archive at all / this rule / everything to the archive, if 20% of the chance matches are lasting objects (slope 0.43, a third real, sharp, 2,100 pairs): viewers 10%: 49 / 49 / 69%; viewers 40%: 10 / 11 / 23% (the third number of each is from a run before the exposure was mended, so a little too high).

**When "found" is impossible.** The smallest p by rank is 1/1,000 with 999 shifts and 1/600 with 599. So if the three largest W's of the survivors multiply to more than 7.5 (999 shifts) or 4.5 (599), nothing can be "found". In the seen pairs W was 1.04 to 1.24, so three of them give at most 1.9.

**Stars that slip through.** Shifts cannot show them: a real star matches only at the true place. Never minus Once does, and the step "all nights" does it better.

| Result | Rule |
|---|---|
| **Found** | V - O is 3 or more AND p is **0.0075** or less (Harvard's share, part 8), **both before and after the step "all nights"** |
| **Limit** | no pair is Never or undecided before that step. The largest real share is printed for every outcome |
| **Inconclusive** | all else; all survivors are shown |

If all survivors share one camera or site, we say so.

**All nights, before the word "found" is used.** Every surviving true match is asked about on all nights: first all our own plates, then the archive, one request at a time, in an order fixed by hashing the plate names, so all years are mixed. We stop at **180 usable nights** (those from the first checks included) or 340 plates asked. "Seen" means what the box in part 2 says.
- **Two or more** nights in all show it: the survivor leaves V. Exactly one: it stays, and we say so next to it.
- **Fewer than 95 usable nights: "too few nights".** The survivor leaves V for the word "found", but stays in it for the limit. Too little evidence is never a find. By plate records about 1 place in 40 has too few. (95, because an object leaves only when TWO nights show it: with 93 nights, one that shows on 1 night in 20 is seen twice or more in 95% of cases. To see it once, 59 would do.) *How many nights there are:* for the middle pair 676 plates of the archive cover the centre of the field, for a quarter of the pairs fewer than 414, for 1 in 20 fewer than 178; about 60 to 80% of them are usable. In the first checks a place gets 10 to 20 nights (quarter points 10, 12, 17). **About 19% (600 pairs), 15% (1,500) and 13% (2,100) of the places cannot reach 180 usable nights.** They get a weaker test, down to 95 nights. The simulation uses the real number of each pair.
- Shifted matches do not get this step. O stays as it was. So V - O can only fall.
- **p is the larger of the values before and after.** Version 3 would have needed this: p by rank can get *smaller* when a survivor leaves, because the product loses a factor W (2,227 of 14,029 simulated cases).
- The limit in part 4 keeps V from before this step.

*Why 180.* At 180 planted places an archive night showed something 0 times, which says little by itself. At 11,397 empty places in the same pictures: 20 times, so 0.175% per place (upper 95% end 0.26%); the spot had to be of like brightness, as in the box. The fields: 6 the first time, 9 the second, two of them in the crowded Magellanic Cloud. A match has two places. We count twice the rate, because at 30 arcsec or more, and for near objects seen from two stations, the two circles do not overlap: **0.35% per night** (upper end 0.52%). (In 664 planted flashes the halves were 9 arcsec apart in the middle; then it is 1.42 times.) A real flash stays if none of the first 15 nights shows something and at most one of the others does: 0.9965^15 x P(at most 1 in M - 15). M = 180 keeps **84%**, 110 would keep 91%. An object that shows on 1 night in 50 gets through with a chance of 0.115 at 180 nights and 0.32 at 110. In the simulation of the whole plan (600 pairs, viewers who let 94% of real objects pass) ten such objects gave a false "found" in about 2% of lists at 180 nights and about 24% at 110. (That is less than the chance that 3 of 10 get through the nights, 10% and 67%, because they must also be on pairs we search, pass the viewers, and beat the shifts.) So we take 180 and pay a few points of power.

*What the whole test does*, from the first shift to the last night (`plan_sim.py`, `plan_sim_180.txt`). The lists are those of version 6.1. The new list lowers the expected flashes by 7% for 2,100 pairs and raises them by 5% for 600. The chances of "found" with that list stand in the table at the end of this part; the others are provisional, estimated from the practice so far, and were made with the list of version 6.1. In it: type, expected share and other nights of each pair from the plate records; 7% of pairs failed; 6% of matches undecided; chance matches as in 17 seen pairs (1.4 for 600 pairs, 4.6 for 2,100); 20% of chance matches lasting objects; expected flashes with the shares **after** the brightness repair. 6,000 lists for each number at slope 0.43 (error at most 0.65 points), 600 at 0.30. The lists of different N are drawn separately, so differences of less than 2 points between columns mean nothing.

*How to read them:* bold = the viewers as measured in the rehearsal (7.7% of chance matches pass both; of real flashes 84% of the sharp, 43% of the round, 25% of those like star images). In brackets: all four rates at the bad or at the good end of their 95% limits.

**Chance of "found" if a third is real, slope 0.43, in %**

| | 600 | 1,500 | 2,100 |
|---|---|---|---|
| flashes sharp | **26** (15 to 31) | **48** (19 to 71) | **58** (21 to 72) |
| flashes round | **8** (2 to 17) | **15** (2 to 51) | **19** (2 to 50) |
| flashes like star images | **2** (under 1 to 10) | **4** (under 1 to 37) | **6** (under 1 to 35) |

**The same if all marks are real**

| | 600 | 1,500 | 2,100 |
|---|---|---|---|
| flashes sharp | **85** (68 to 90) | **99** (89 to 100) | **100** (94 to 100) |
| flashes round | **50** (18 to 74) | **81** (26 to 98) | **87** (28 to 98) |
| flashes like star images | **23** (3 to 59) | **45** (3 to 93) | **55** (3 to 95) |

**The same if a third is real, slope 0.30** (600 lists)

| | 600 | 1,500 | 2,100 |
|---|---|---|---|
| flashes sharp | **100** (100 to 100) | **100** (100 to 100) | **100** (100 to 100) |
| flashes round | **100** (99 to 100) | **100** (100 to 100) | **100** (100 to 100) |
| flashes like star images | **99** (66 to 100) | **100** (90 to 100) | **100** (94 to 100) |

**Chance to rule out a third if nothing is there, in %** (version 6.2: tested band only, weights as in appendix A; `many62.jsonl`)

| | 600 | 900 | 1,200 | 1,500 | 2,100 |
|---|---|---|---|---|---|
| slope 0.43 | **0** | **0** | **0** | **0** | **0** |
| slope 0.30 | **92** | **97** | **98** | **98** | **99** |

**False "found", in %** (largest of the four viewer settings)

| | 600 | 1,500 | 2,100 |
|---|---|---|---|
| nothing real | 0.02 | 0.00 | 0.02 |
| 10 / 21 / 27 rare flarers, shown on 1 in 50 nights | 2.4 | 3.2 | 2.9 |
| 10 / 21 / 27 rare flarers, shown on 1 in 20 nights | 0.0 | 0.0 | 0.0 |

**If the number of chance matches is not what we expect** (measured viewers, a third real, sharp, slope 0.43)

| | 600 | 1,500 | 2,100 |
|---|---|---|---|
| half | 24 | 63 | 69 |
| twice | 20 | 32 | 27 |
| four times | 13 | 14 | 11 |

**Work**

| | 600 | 1,500 | 2,100 |
|---|---|---|---|
| chance matches at the true place, before the viewers | 1.4 | 3.3 | 4.6 |
| pictures to judge, both viewers together | 2,600 | 6,200 | 8,500 |

**More pairs, new list** (slope 0.43, a third real; viewers of the rehearsal; `many62.py`, 3,000 lists or 400 invented surveys a number; errors up to 1 point for "found", 2.5 for "ruled out")

| | 600 | 1,500 | 2,100 | 3,000 | 4,000 | 4,688 |
|---|---|---|---|---|---|---|
| found, sharp, % | 26 | 43 | 51 | 42 | 43 | 31 |
| found, round, % | 9 | 12 | 17 | 9 | 9 | 6 |
| found, like star images, % | 3 | 3 | 6 | 2 | 3 | 1 |
| a third ruled out at slope 0.30, % | 92 | 98 | 99 | 99 | 99 | 99 |
| the same, if rare flarers exist (1 night in 50 / in 20), % | 49 / 63 | 60 / 78 | 56 / 79 | 59 / 82 | 51 / 76 | 47 / 73 |

**Rare flarers: one fixed assumption.** K(N) = 10 x A(N) / A(600) objects in no list, each showing on 1 other night in 50; A(N) = area x shared time of the first N pairs. That gives 10 for 600 pairs, 21 for 1,500, 27 for 2,100. The number 10 is an assumption. Nobody has counted such objects. In the simulation the objects are placed on pairs, each object on one pair. An object in a field that several pairs share is asked on all of them as other nights, so it can count twice only if it flares on two of our nights and on at most one further night of all that are asked, or on two pairs within 3 days. The second case is caught by the rule "one object counts once". The middle pair has 676 other plates over its field centre.

**What the tables say** (*all provisional, viewers of the rehearsal of 24 December*)
- **The viewers decide, and they lose too much.** At slope 0.43 with 2,100 pairs a third real would be found in 51% of cases if the flashes are sharp, 17% if round, 6% if they look like star images.
- **At slope 0.43 this plan cannot rule out a third, with any number of pairs, not even if nothing is found.** A third is ruled out only if all three kinds are, and too few round and star-like flashes get past the viewers. At slope 0.30 it can: in about 99 of 100 tries with 2,100 pairs, if nothing is there.
- **How many pairs: no size between 1,200 and 2,100 is clearly best.** The chance of "found" does not rise evenly; it goes up in a saw-tooth. The reason is p by weights: with 1,200 pairs three survivors are enough for p in 79% of the lists, with 1,500 in 2%, with 2,100 never; then four are needed. More pairs bring more flashes and make up for it, until the next step comes. Where the steps lie depends on how many chance matches the viewers let through. A third real, slope 0.43, sharp / round / star-like, in % (`size62.py`, error up to 1 point):

| viewers pass, chance matches | 900 | 1,200 | 1,500 | 2,100 | 3,000 |
|---|---|---|---|---|---|
| 4.3%, x 1 | 42 / 15 / 5 | 52 / 23 / 8 | 60 / 26 / 9 | 61 / 27 / 10 | 58 / 17 / 6 |
| 6.0%, x 1 | 43 / 15 / 6 | 52 / 21 / 8 | 57 / 22 / 8 | 51 / 16 / 5 | 56 / 20 / 6 |
| 7.7%, x 1 | 44 / 16 / 6 | 50 / 19 / 7 | 42 / 12 / 3 | 53 / 17 / 5 | 42 / 10 / 2 |
| 10.0%, x 1 | 42 / 16 / 6 | 36 / 10 / 3 | 44 / 13 / 4 | 36 / 8 / 2 | 41 / 9 / 2 |
| 12.6%, x 1 | 27 / 6 / 2 | 38 / 9 / 3 | 40 / 11 / 3 | 37 / 8 / 2 | 27 / 5 / 1 |
| 7.7%, x 0.5 | 43 / 15 / 6 | 54 / 22 / 8 | 59 / 25 / 10 | 66 / 30 / 12 | 57 / 19 / 5 |
| 7.7%, x 2 | 26 / 7 / 2 | 37 / 11 / 3 | 28 / 5 / 1 | 29 / 5 / 1 | 19 / 3 / 1 |

The first number is the share of chance matches that both viewers let pass (rehearsal 7.7%, 95%: 4.3 to 12.6), "x" the number of chance matches against what we expect.
- Not in these numbers: the two new steps for true survivors (second images, JPL). They can only lower "found". Of 1,484 planted flashes 12 (0.8%) could be tested for a second image on neither plate, and none was taken out.
- False "found" by chance alone stays far below our share.
- **Rare flarers can pass it:** 3.2% at worst.
- The number of chance matches comes from 17 seen pairs; for the late, shallower pairs nobody has measured it.

**What no rule can do.** A real object bright on one night only and in no list passes everything: a flaring star, a new star, an unknown comet. The seen pairs held such cases: LD 340 showed on none of 10 other nights and only a list named it; VW Hydri showed on 2 of 3 other nights. So "found" means "light in the sky that we cannot explain".

## 4. The limit
U = 3.00, 4.74, 6.30, 7.75 for 0, 1, 2, 3 survivors. These are 95% limits and do not depend on the 0.0075. **Survivors for the limit = pairs that are Never or undecided**, counted before the step "all nights". Nothing is taken off; a survivor explained later still counts.
**Outer area, in one sentence:** the sky inside the common circle where both scans have 6 matched stars within 1 degree, in parts of the plate that passed our position fit, where plate 2 still has them after every shift. It reaches up to 1 degree beyond the edge of a scan. Open and hidden flashes are both put at random into this outer area, and one that falls off a scan counts as lost. So the loss at the border is taken off **once**, in the found share, and outer area x found share holds only sky that is on both scans. (*Usable area* in tables = outer area x share of planted flashes that fell on both scans. It is printed for information and never enters X.)
**X in words** (every symbol, constant and draw: appendix A; program `limit.py`): X is the number of finds to expect if a third of the marks were real. It is the sum over all pairs of sky area x hours x rate of flashes x share found by the automatic steps, times F, the share that also survives the rest (shape, both viewers, first nights), measured by the hidden flashes. X5 is its low end: 5% of 10,000 draws lie below.

**Only the tested band counts.** Hidden flashes lie between 2.2 magnitudes above the limit L of a pair and L itself. X holds flashes in this band and no others. Outside it nobody has measured F, so **we claim no limit there.** What that leaves out, by the open flashes of 9 seen pairs (star copies / round / sharp):

| slope | in the band | brighter than the band | fainter than L |
|---|---|---|---|
| 0.16 | 68 / 66 / 75% | 28 / 22 / 22% | 4 / 12 / 3% |
| 0.30 | 75 / 70 / 82% | 19 / 13 / 14% | 6 / 17 / 4% |
| 0.43 | 79 / 70 / 87% | 12 / 8 / 8% | 9 / 23 / 5% |
| 0.60 | 80 / 67 / 89% | 6 / 3 / 4% | 14 / 30 / 7% |

So every limit reads "for flashes in the tested band". With slope 0.16 a quarter to a third of the expected finds lie outside: there is no limit on the whole range at that slope, and we do not state one. A survivor outside the band still counts as a survivor, which works against us.

**Hidden and open flashes are weighted like X.** Version 6.1 gave every hidden flash the same weight. X does not: deep pairs and faint flashes carry most of it. Now the hidden flashes are *drawn* where X comes from (part 5), and what is left of the difference is put right by weights, for each slope exactly. The effective number of hidden flashes is printed with each slope. *What the change does* (2,100 pairs, viewers of the rehearsal, a third real, star copies / round / sharp; `band62.txt`, `many62.jsonl`):

| | X at 0.30 | X5 at 0.30 | X at 0.43 | X5 at 0.43 |
|---|---|---|---|---|
| version 6.1 | 31 / 51 / 97 | 13 / 29 / 70 | 1.6 / 2.6 / 4.9 | 0.7 / 1.5 / 3.6 |
| **version 6.2** | 22 / 33 / 74 | **13 / 21 / 47** | 1.2 / 1.7 / 4.0 | **0.7 / 1.1 / 2.5** |

"A third real" is ruled out for a slope if X5 is at least U for star copies, round and sharp flashes alike. Largest real share = U / (3 X5).
**The same event on both sides.** A survivor for the limit is a pair that is Never or undecided. A hidden flash counts as kept if it ends Never or undecided.

**Is the sum right?** Skies one to three were used while the program was built, and faults were found with them (`test_x.txt`). They are **regression checks, not proofs.** For version 6.2 a *fourth* sky was specified first (hashed in our log at 02:09:11 UTC on 25 December, `sky4.txt`, SHA-256 `7a90a36e8c49ae331521a4b025fd07657131a9c70ac3721e0091b2d3570ac901`), with 300 hidden flashes. It met its mark (`sky4_result.txt`). When the hidden flashes became 600, the test was made again: a *fifth* sky, same world, same mark, new seed, hashed in our log before it ran (`sky5.txt`, SHA-256 `bc39a8d54dc317ad0863e9153e3d6632581a7149e3e0d1d2a948695e434ed822`). In that world the loss F depends on brightness and on the site, the limits of the pairs are wrong by 0.2 magnitudes and the common brightness scale by 0.1, model stars are found 1.7 times too easily, and New Mexico has twice and Oak Ridge half the exposure. 1,000 invented surveys for each size. **Mark:** X5 at or below the truth in at least 95.0% of all surveys and in no line below 93.6%; X / truth 0.93 to 1.05; the stated limit holds in at least 95% for every true share from 0.05 to 1.

| pairs | slope 0.30: X / truth (S / U / F) | X5 at or below the truth, % | limit holds, lowest, % | slope 0.43: X / truth | X5 at or below, % | limit holds, lowest, % |
|---|---|---|---|---|---|---|
| 600 | 1.00 / 1.02 / 1.00 | 97.5 / 96.4 / 96.1 | 98.7 | 1.00 / 1.02 / 1.00 | 97.3 / 96.5 / 96.7 | 99.6 |
| 1,500 | 1.02 / 1.02 / 0.99 | 96.9 / 96.5 / 96.7 | 98.5 | 1.02 / 1.02 / 0.99 | 96.2 / 97.3 / 97.1 | 99.5 |
| 2,100 | 1.00 / 1.02 / 0.99 | 97.1 / 96.7 / 95.3 | 97.6 | 1.00 / 1.02 / 1.00 | 97.0 / 97.1 / 96.0 | 99.3 |

**The mark was met:** X5 was at or below the truth in 96.7% of all surveys, in the worst line in 95.3%; X / truth lay between 0.99 and 1.02; the stated limit held in at least 97.6%. This tests the sum and the draw of the hidden flashes. It does not test the search, the viewers, the slope or the Palomar rate.

*What a limit cannot separate:* U / (3 X5) is a limit on the product of real share, slope, brightness scale and darkening by very short light. We measure none of the last three. So it is a limit "if these are as assumed", and every limit is printed with its slope. X5 holds an error of 0.1 magnitudes of the brightness scale. It does **not** hold an error of the slope, of the Palomar rate or of the darkening. Slopes 0.16, 0.30, 0.43, 0.60; nobody has measured the true one.
**Expected before we start**, failed pairs taken off, a third real, tested band, after viewers and first nights (star copies / round / sharp). **Provisional**, estimated from the practice so far:

| N | slope 0.30: X | X5, mean | lowest of the three, mean | slope 0.43: X | X5, mean | lowest, mean |
|---|---|---|---|---|---|---|
| 600 | 11 / 17 / 38 | 6 / 10 / 23 | 5.9 | 0.6 / 0.9 / 2.0 | 0.3 / 0.5 / 1.2 | 0.3 |
| 900 | 15 / 22 / 50 | 9 / 13 / 32 | 7.9 | 0.8 / 1.2 / 2.7 | 0.5 / 0.7 / 1.7 | 0.4 |
| 1,200 | 18 / 26 / 60 | 10 / 16 / 38 | 9.1 | 1.0 / 1.4 / 3.2 | 0.5 / 0.8 / 2.0 | 0.5 |
| 1,500 | 19 / 29 / 66 | 11 / 18 / 41 | 10.1 | 1.1 / 1.5 / 3.6 | 0.6 / 0.9 / 2.2 | 0.5 |
| 2,100 | 22 / 33 / 74 | 13 / 21 / 47 | 11.5 | 1.2 / 1.7 / 4.0 | 0.7 / 1.1 / 2.5 | 0.6 |

The lowest X5 has to reach 3.00 with no survivor, 4.74 with one, 6.30 with two. **At slope 0.43 a third cannot be ruled out, whatever comes out. At 0.30 it can:** with 2,100 pairs the lowest X5 is 11.5 on average, but it is above 3.00 in 100, above 4.74 in 97 and above 6.30 in 92 of 100 invented surveys. *What is in these odds:* the error of the hidden test, and the correction for kinder viewers (part 5) for viewers who are in truth not kinder. Without that correction it would be 99 instead of 99 of 100. *What is not in them:* **rare flarers. They are the next limit.** If the objects of our fixed assumption (part 3) exist, about 5 of them would stay as survivors if each shows on 1 night in 50, about 3 if on 1 in 20. Then a third would be ruled out in 56 or 79 of 100 tries only.
*Where these numbers come from.* A model from plate records, scaled to 226 seen pairs (error of the scale about 17%), and found shares measured **after** the brightness repair on 9 seen pairs (`shares_after.py`). For 600 pairs without failures they come to 3.3 / 3.2 / 3.0 at slope 0.43; drawing the 9 pairs again moves that between about 2.3 and 4.4.
*Two faults of version 5, repaired on 24 December, found from plate records and used plates only.*
- **Border.** The "usable area" counted places up to 1 degree beyond the outermost star, so also a strip off the plate, and planted flashes that fell off the scan were left out of the found share. That made the *usable area* about 1.13 times too large on 226 seen pairs (1.6 to 1.8 times on ten pairs with two large lenses). Expected flashes, and so a limit of version 5, would have been too strong by about 1.07 to 1.08 times, both faults together. Now a flash off the scan counts as lost. `test_film.py` fails if this comes back: it also checks that the usable area is never larger than the sky that both scans share.
- **Plate sizes.** The table of plate sizes had the long and the short side swapped, and some series had a wrong size (the scans of ka and kb have 18 to 19% less area than the table said). The outlines now use the middle size of the whole scan, margin included, of 80 other plates, drawn at random, of each of 22 series (`plate_sizes.py`). Within most series the area of a scan varies by 1 to 6%; ka, kb, ai, ke and kg vary by 10 to 20%, a and rl more.
- **What each repair does** (`exposure.py`, `exposure.txt`; same pairs in every line):

| | 2,100 pairs: sky both plates share, million sq. deg. x hours | usable of it | expected flashes at 0.43, star copies / round / sharp |
|---|---|---|---|
| version 5 | 3.21 | 1.75 | 7.3 / 7.0 / 6.7 |
| border alone | 3.21 | 1.59 | 6.6 / 6.3 / 6.0 |
| sizes alone | 3.06 | 1.70 | 7.6 / 7.3 / 6.9 |
| **both** | **3.06** | **1.55** | **6.8 / 6.5 / 6.2** |

  Flashes fall by 7% and usable area by 11%, because the pairs that carry most of the expected flashes (narrow fields, deep plates) turned out a little larger, and wide New Mexico pairs, which carry few, smaller.
- **For the result itself no middle size is used.** Usable area is measured on each plate's own scan when the pair is searched. The sizes above serve only this forecast and one check: usable area above the shared outline (by more than 5% and two errors) stops the program.
- **Where planted flashes end** is counted in whole numbers that add up, for each pair and in all: off a scan (which one), no star to copy, not found, too faint, wrong size, star near, places do not agree, out by a check, left. In the 9 seen pairs, all kinds but star copies: 4,050 planted = 408 off a scan + 464 not found on both plates + 703 too faint + 858 wrong size or length + 276 star near + 84 places do not agree + 28 out by a check + 1,229 left.
- **The order of the list was kept, and we say so openly.** (Numbers of this point: before pairs were struck for their records.) It was made with the faulty table of plate sizes. The faults were found before posting. Duet decided on 24 December 2026, 12:18 CST, before any plate of the list was asked for or opened: the 2,100 pairs and their order stay. With the right sizes 1,965 of the 2,100 pairs would be the same, and 501 of the first 600 would be in the first 600 (596 of them in the 2,100). The price: a new order would bring 2% more expected flashes at 2,100 pairs and 14% more at 600 (slope 0.43). All 2,100 pairs still fit the rules of the choice (at least 30 minutes shared, at least half of the longer exposure, some shared sky; there never was a rule for a smallest area). One shares less than 1 square degree, 6 less than 25. They stay in, and only their true exposure on the scans counts. **Heidelberg part A** is not part of this plan: we know of no decision, made before posting, that the plan needs it. For a joint limit too: we cannot promise.

## 5. Planted flashes
**Open**, 550 per pair, for the found share: star copies, model stars, round (a star image without the motion), sharp, very sharp (26 microns), double glints, trails, and 1, 10 and 60 second flashes of an object that stands still above the turning Earth. Each plate has its own scale, blur, darkening and place along its measured star motion. They are taken out of both lists before anything is matched or shifted, so they never meet viewers or archive. Their found share ends at the automatic checks and our own nights.
**Hidden**, after the main viewing: 600 in 60 copies of searched pairs, 10 in each, plus 20 copies with nothing: 300 star copies, 160 round, 80 sharp, 15 / 10 / 5 of 1 / 10 / 60 seconds, 10 very sharp, 10 double, 5 and 5 trails.
- *A copy that fails.* A copy is searched like a pair, at most three times. **If it is given up, all its hidden flashes count as lost,** with their full weight in F; it also stays one of the clusters when X5 is drawn. That works against us. The real pair of that copy was searched before without failure, so we expect none or very few. The list of copies given up is fixed and hashed with what was planted where, before the second viewing. A copy without a result that has not failed three times stops the program. The number is printed with the result.
- *Why 600, and why so many star copies?* Until 25 December there were 300, with 80 of each main kind. Invented surveys showed that this was too few: with 2,100 pairs X5 came out as exactly 0 in 28% of them, because only about 7 of the 80 star copies get past the program and the viewers. That was the main reason why the chance to rule out a third stopped growing with more pairs, not a lack of pairs (`why62.py`, `why62.txt`). With 600 in the same 60 copies the chance at slope 0.30 rises from 65% to 99% in that study. We changed it because of these simulations, **before any plate of the list was opened** and before the practice was viewed.
- *Do 10 in one copy disturb each other?* Each lies at least 450 arcsec (7.5 arcmin) x pixel factor from every other one. If none of its 80 drawn places is free, it is not planted and **counts as lost**, which works against us. *Tried* (`ten_alone.py`): 30 flashes on three used pairs, each alone and with nine others: the same answer for all 30.
- *What the viewers see:* a second list, made by the same program as the first. For every matched spot of a copy, two spots of chance matches from the main viewing come again, turned anew, if there are enough; ordinary spots are mixed in. Their second answers serve only to measure whether the viewers were kinder (next point). The viewers get the pictures and the rule sheet only. They are not told that flashes are planted, how many, of which kinds, or what share of the list they are. **We say it openly here: the hidden flashes come in a second viewing, after the main one.**
- *Were the viewers kinder the second time?* (`second_view.py`, fixed before any viewing.) The chance matches that come again measure it: same spots, new names, new turn, new order, drawn without looking at any answer. For each viewer k = yes the second time / yes the first time. KIND = max(1, k of viewer one) x max(1, k of viewer two). **X and X5 are divided by KIND. Above 1.5 no limit is stated at all.** There is no free margin: any measured kindness counts. A viewer who was stricter the second time changes nothing, and does not make up for the other one. *How many repeats:* at least 800 spots for each viewer if there are so many. With 400 and viewers as in the rehearsal, and if one answer in ten changes without a reason (**an assumption, not measured**: in the rehearsal each viewer gave the same answer to 10 of 10 pictures shown twice, which is too few to measure a share of one in ten; if a later practice measures it, the number is posted before the freeze), KIND comes out within about 18% of the truth in 9 of 10 cases, and viewers who are not kinder at all lose 4% in the middle case. Below 400 the upper 95% end of k is used in its place. *Why not one list with the main viewing?* The places are drawn only after the main answers are hashed, so that nobody can fit the answers to them.
- *Which pairs:* drawn by the final seed from **all pairs that count**, each with a chance in proportion to its exposure = area x hours x rate at slope 0.36 at its limit. A pair can be drawn twice; for all errors it is then one cluster.
- *How bright:* over the whole band, from 2.2 magnitudes above the limit of the pair down to the limit, denser towards faint light like the rate at slope 0.36.
- *Where this comes from:* area, hours, exposure time and limit of every pair, as the search measured them, stand in `basis.csv`. Slope 0.36 and the law of the rate stand in the frozen program. Nothing in it comes from finds. The hash of `basis.csv` is posted with the hash of the main answers, before the public number exists.
- *Why 0.36:* between 0.30 and 0.43, so both slopes keep weights close to one. Any other value would also be right after weighting, only less exact.
- *What was dropped:* until version 6.1 a list of 60 pairs out of the first 600 was fixed beforehand (`sample60.csv`). It is no longer used. Those pairs were chosen without regard to exposure, so a few deep ones decided the result, and the first 600 have another mix than the 2,100. A draw by the seed needs no list.
- The hidden practice of 24 December (below) covers 0.3 to 2.2 magnitudes above the limit. It says nothing about the faintest 0.3.

Where they go follows from the seed in part 6. The hash of the file of what was planted where is posted before the second viewing.
**What goes into X:** appendix A. Hidden flashes go through everything; open ones end at the automatic checks and our own nights.

*Found shares so far* (flashes brighter than the limit of the pair):

| what | date, code | star copies | round | sharp |
|---|---|---|---|---|
| open, 8 practice pairs | before the repair of 24 Dec; not used any more | 0.36 | 0.57 | 0.56 |
| hidden, same pairs, whole chain | before the repair; not used | 2 of 7 | 6 of 8 | 4 of 9 |
| open, 9 other seen pairs | 24 Dec, after the repair (code list 57e4d40c) | 0.42 | 0.54 | 0.51 |
| hidden, 3 of them, whole chain | 24 Dec, after the repair (57e4d40c) | 1 of 2 | 1 of 2 | 2 of 3 |

**Larger hidden practice after the repair** (24 December; 8 copies of used pairs, 20 flashes each, placed by a key that stayed closed; the same flashes searched with the new and the old brightness scale; `practice_after.py`). Counted up to the checks near by, brightness evenly 0.3 to 2.2 magnitudes above the limit:

| | planted | left, new scale | left, old scale | only new / only old |
|---|---|---|---|---|
| star copies | 54 | 26 (0.48) | 21 (0.39) | 5 / 0 |
| round | 53 | 25 (0.47) | 16 (0.30) | 10 / 1 |
| sharp | 53 | 26 (0.49) | 18 (0.34) | 8 / 0 |

The error of one share is about 0.07. The gain comes from three of the eight pairs (7 against 0, 8 against 1, 8 against 2); on the others both scales found about the same. The two viewers then let 30 of the 60 shown pass (part 2). The nights were not done for these copies; in the main simulation they cost 5% at the first check and about 11% more at the step "all nights".

## 6. The seed of the hidden flashes
**Who has access to what.** Kitty makes and keeps the secret seed. **Kitty is an AI**, and so are Duet (who decided the rules until 24 December), Server Claude (who has led since then and also runs things) and its helpers (one of them wrote this program). Nick is the only person in the team. Nick owns the computers and accounts and could open anything on them, the seed and the results included. The companies that run the AI services and the cloud machine could too. The key that seals the results lies on the same machine as the results, so sealing keeps honest people from looking by accident; it does not stop somebody who wants to look. Nobody outside this group has checked anything. The secret seed is not enough alone for that reason: it is mixed with a public random number that does not exist yet when the main answers are hashed.

**The public number** comes from drand, network "quicknet": a group of organisations that together publish one signed random value every 3 seconds. Chain hash `52db9ba70e0cc0f6eaf7803dd07447a1f5477735fd3f661792ba94600c84e971`, first round at Unix time 1692803367. We use the field `randomness` (32 bytes), which must be the SHA-256 of the field `signature`.

| | time | round |
|---|---|---|
| main round | day 19 after the start of the run, 12:00 UTC | written into the freeze entry |
| fallback round | day 22, 12:00 UTC | written into the freeze entry |

*Not known on the day of this post:* the run starts on the day after the freeze, and the freeze comes when the sample's checksum is registered with the contest (part 9). So both dates and both round numbers are filled in at the freeze, by the formula in the next line, and are part of the freeze entry.

Number of the round that comes out at Unix time t: 1 + (t - 1692803367) / 3, rounded up.

**What we trust.** That the operators of drand do not work together to know a round before it is out. A threshold of them could. Nobody can check that from outside.
**Posted values are used letter by letter.** The freeze entry prints: the SHA-256 of `CODE_SHA256`; the chain hash above; the network's public key; both round numbers; the labelled hash of the secret; numpy 2.4.6. They also stand in `posted.json`. At the planting the program compares each with what is there. One different character, another numpy, or a worked example (below) that does not come out: it stops. If this text and the program say different things about the seed or the draws, nothing is planted, and there is no limit.
*`CODE_SHA256`, one meaning:* the text file with one line for each frozen file: 64 small hexadecimal characters, two blanks, the file name, a line feed; order as in `freeze.py`. Its own SHA-256 is that of all its bytes, line feeds included. A program that is mended later (part 9) does not change it: the seed always uses the posted one.

**Order in time.** "Posted" and "shown" always mean: as a comment under this plan's post on ResearchHub (researchhub.com), and the time is the one that this place prints beside the entry, in UTC. Our own clocks do not count. If that place is down at a deadline, the entry is made in the public code repository that the post links to, under the same rule (the time that its host prints). *The address of that repository is not fixed in this text; it stands in the post and in the freeze entry.*
1. At the freeze: the labelled hash of the secret, in the freeze entry. It is **not** posted with this first post, because the program list it belongs to is not final before the freeze.
2. Main answers complete. Posted together, before the main round comes out: the hash of the answers, of `basis.csv`, and of `zones.enc` (the closed list of places of all true matches that both viewers passed; nothing is planted near them). **Later than the main round: stop.** Then this hidden test is dead, there is no second round for it, and no limit and no "found" is stated from it.
3. Kitty shows the secret, as one line of 64 small hexadecimal characters, at least one hour before the main round. Shown later, not shown, or not fitting its hash: **32 zero bytes** take its place, even if it would fit. The seed is then the public number alone, and the test goes on.
4. The main round comes out. **One valid copy from any source is enough and must be used:** any relay, any archive, anybody who sends one. Valid means: the right round, `randomness` = SHA-256 of `signature`, and a signature that fits the public key (`drand_check.py`, library py_ecc 8.0.0). `hide.py fetch` asks four relays and writes time, source, answer and hash of every try into `fetch_log.csv`, which is posted.
5. The program plants; the hash of the closed plan is posted.
6. Second viewing; its answers are hashed. Anyone can redo all of it.

**The fallback round** counts only if no valid copy of the main round is known from any source when the fallback round comes out. **Any valid copy of the main round that was public before that moment cancels it**, whoever finds it and whenever; a limit already stated with the fallback is then withdrawn. The program refuses the fallback if a valid copy of the main round lies in the folder. If there is no valid copy of the fallback round within 24 hours either: stop, no limit and no "found".

**The recipe.** LP(x) = length of x in bytes, as a 4-byte number with the big end first, followed by x. All parts are raw bytes, not hex text; labels are ASCII.
> posted hash = SHA-256( LP("lostlight-2026-hidden-commit-v1") LP(secret, 32 bytes) )
> final seed = SHA-256( LP("lostlight-2026-hidden-seed-v1") LP(secret, 32 bytes) LP(`randomness`, 32 bytes) LP(round number, 8 bytes, big end first) LP(chain hash, 32 bytes) LP(SHA-256 of `CODE_SHA256`, 32 bytes) LP(SHA-256 of `basis.csv`, 32 bytes) ), written as 64 small hex characters

The draws and a worked example: appendix B.

**The posted hash is not the plain SHA-256 of the 32 bytes.** It has the label in front, as in the first line of the recipe, and only `python3 hide.py commit SEEDFILE` prints it (SEEDFILE: one line, the secret as 64 hexadecimal characters). `hide.py` compares with this hash and with no other. A plain SHA-256 of a fitting secret would be refused as "does not fit". So before the plan counts as frozen, Kitty's hash must be made with this command, and the freeze entry says so. Example to check a program: for the secret 000102...1e1f (the 32 bytes 0 to 31) the posted hash is `b93dc09186fa9b69632c521358159ad72450d1be59fbf9cb79a8a24a7efaa77a`; the plain SHA-256 would be `630dcd2966c4336691125448bbb25b4ff412a49c732db2c8abc1b8581bd710dd` and is wrong here. This secret is a new one, never the one of the practice (that is public, and has another label: `lostlight-2026-practice-commit-v1`).

The secret is 32 bytes from the random generator of the operating system (`os.urandom(32)`), never a text somebody thought up; its file may be read by its owner only.

`test_seed.py` works out the example a second time without `hide.py` and tries every refusal named above.

## 7. Other safeguards
**Brightness scale.** Each plate gets its own, from listed stars the plate can show (to 0.75 magnitudes below its depth). Until 24 December the program took the nearest star of the whole list. In crowded fields and on shallow plates that was often a much fainter neighbour, and planted flashes came out up to 3 magnitudes too faint. The found share there went from 5 to 45% (T085), 21 to 48% (T073) and 0 to 29% (T111) after the repair. The hidden flashes test practised below was done before it.
**Star lists.** Every list is compared with separate Gaia counts, in all and for every half magnitude; every part of a field must hold stars; the list must grow to its faint end. Checked at the start and the end.
**Clock and position.** If fewer than half of the asteroids expected over all pairs turn up, we claim nothing. The chance that an asteroid hides a real flash is below 1 in 10,000 at every site.
**Seen before.** T001 to T240 (226 usable pairs, older rules): no flash. Nine open sources there were known objects (`lap_log.txt`). The practice of the whole chain is in part 5; nothing unplanted came through in either run. One helper was both viewers.

**What Harvard itself warns about** (its list of known issues, dasch.cfa.harvard.edu/dr7/ki/), and what we do:

| known issue | what covers it here | what is NOT covered |
|---|---|---|
| **Wrong sky positions**, most likely in the wide "meteor" and "patrol" series. **980 of the 1,200 plates of our first 600 pairs (82%) are of the series that Harvard names; of all 4,200 plates of the plan 3,367 (80%)** | We never trust the archive position. The plate is cut into 144 tiles; in each, the common offset to bright stars must stand out (at least 12 stars, and 5 times the background plus 6). **Fewer than 12 solved tiles: the archive position is dropped** and a second start looks for shift, turn, mirror and scale from the plate's own bright stars. Still fewer than 12: the plate is not usable. After the fit, a place counts only if 60% of its 40 nearest bright spots lie within 15 arcsec (scaled) of a listed star | A plate whose record names the wrong field: it is thrown out, not rescued. A wrong date or time in the record: only the asteroid check sees that, over all pairs together |
| **Wrong dates and times** (found by us; the archive's list does not name them). In four New Mexico cameras plates step back by about a day in the row of their numbers 70 to 130 times each, in Bloemfontein 0 to 2 times | Pairs whose dates may differ, or that the archive never solved, are struck (part "What we search"). Three days for other nights. Survivors on New Mexico pairs are asked about three days | **A whole night dated wrong in every camera cannot be seen** in the numbers. Such a pair is still simultaneous, so a flash is still on both plates. But an asteroid could pass as new if the error is more than one day. Our own asteroid check (below) sees a wrong day only where a bright asteroid stands in the field, over all pairs together, not pair by pair |
| **Faint tails of bright stars** on plates that the archive calls plain (found by us) | Every survivor: a picture of 1 degree of each plate, and the question whether a line runs to or through the place | Tails too faint to be seen; tails on two plates of one mount are not in the error share (part 3) |
| **Flaws that look like stars** and pass Harvard's checks | A spot must be on two plates of two cameras at the same place; the shifted matches count how often flaws do that by chance; two viewers; other nights | A flaw that both plates share, such as from the same scanner or the same handling. We know of none |
| **Archive light curves miss detections** that are there | We do not use the light curves. For other nights we look at the picture itself, and a night counts only if a star as faint as the candidate is found on it | One spot missed on a usable night. That makes a lasting object look like "Never" a little more often |
| **Stars split in two, blends, false brightening** | We use the Gaia list, not the archive's. No listed star within 45 arcsec; summed light of faint stars within 40 arcsec | Very crowded fields: spots there are thrown out, so we see less |
| **Colour and long-term brightness errors** | Each plate has its own brightness scale from its own stars | Errors of some tenths of a magnitude; they shift the limits a little |

*How a wrong position is caught, tested* (`test_skypos.py`, `skypos.txt`): the star tables of 4 used plates (4.4 to 15 arcsec per pixel) were put at wrong places on purpose: shifts from 3 arcmin to 20 degrees, turns from half a degree to 180, mirror image, scale 1 to 5% wrong, half of the plate moved, and mixtures. The first refit alone recovers shifts up to 12 arcmin per tile, turns of half a degree and 1% of scale; from 14 arcmin it finds **0** solved tiles. With the second start all 80 plates could be used again (where half a plate was moved by 30 arcmin, only the good half is used). **None of the 80 was used at a wrong place** (more than 30 arcsec, scaled, off in over 2% of the area). The middle error after the repair was 1 to 7 arcsec. Star lists of a wrong field (5 cases): all refused. A second test of the shared map is `test_refit.py`. **This shows that the method works, not how often it fails:** 4 plates, not 80 independent ones. Limit of the test: the star tables hold only spots that the first, right solution had accepted, so they are a little cleaner than a raw plate.

**Our positions, for others.** For every plate the run keeps a sealed file with our refit: solved tiles, a 16 x 16 map of true positions and of our offset from the archive, scatter against Gaia, share of the plate that works, or "failed" and why (`refit.py`). It holds only listed stars, nothing about finds. The files go out only after the results are posted.

## 8. What 0.01 covers, and what we had already seen
**One moment for everything.** *The freeze* is one posted entry with its time: this text, the program list, the other arms' shares and lists, the labelled hash of the secret, the dates and the round numbers, all at once. It comes when the sample's checksum is registered with the contest (part 9). Between this post and the freeze no plate of **any** arm is asked for: Harvard's list, Heidelberg A and B, the rainbow test.
**Shares.** The chance of a false "found" is at most 0.01 for this entry in total: **Harvard 0.0075, the other 0.0025 is not spent by this plan.**
- Harvard had 0.0050 before. 0.0025 came from Heidelberg part B on 24 December, when B was dropped as an arm that can say "found". A share may move only before the freeze, and only if no plate that could count for a claim in that arm was opened. *How to check:* the 156 pairs of B stand in `heidelberg_list.csv` (SHA-256 `a932ff182dc70c875b25b271a8ad84c081922a9052cdfcba7ff1a540f3a2c298`). The test pairs of that arm come from a separate list of seven (B7668a/B7669b, B7624a/B7625b, B5440a/B5441b, B9072a/B9073b, B7807a/B7808b, B9435a/B9436b, B9398a/B9399b). *Corrected in 6.4 from the arm's own logs:* version 6.3 said that five of them were opened; the logs show downloads for both plates of the first six and for B9398a, and plates outside the seven were opened too (the full list is below, under "What we had seen"). No plate named in those logs stands in `heidelberg_list.csv` (checked again on 26 December). That we opened nothing else is our word. If a B plate turns out to have been opened before 24 December, Harvard's share is 0.0050 again, and "found" needs p at 0.0050 or less.
- The other 0.0025 was meant for the rainbow test. **That test is not part of this post and is not frozen with it, so its share is lost for good.** It does not move, and the test cannot come back under this budget.
- 0.01 means a false **"found"** and nothing else. It does not cover limits. Every limit is a 95% limit: it is wrong in up to 1 case in 20, and we write "95%" next to it each time.
- **Heidelberg parts A and B give a limit only, for good.** They never support a "found", also not together with another arm. "Harvard found it and A agrees" is not allowed. Their survivors are not looked at before the rules of Harvard are frozen and Harvard's main answers are hashed. If published, they are labelled "selected, no error charged, no evidence".
- After the freeze nothing moves. A share that is not used is lost.
- Our other private searches (reply clock, rows of Palomar flashes, odd transits, laser lines, drifting planets) are separate. They have their own error budgets and are **not** covered by the 0.01.

**What we had seen on the day of posting** (26 December 2026; put together that day from our logs, and where the logs do not settle a point, we say so):
- Harvard: T001 to T240, 226 usable pairs, searched with older rules; eight of them (T006, T018, T020, T032, T033, T035, T037, T039) and ten more (T073, T074, T081, T085, T111, T123, T177, T186, T194, T202) again with this code. No flash.
- Harvard: other-night cut-outs around places in those pairs: small squares of 20 arcmin from other plates (`used_plates.txt`, `other_night.txt`, `touched_plates.txt`). **The first list of 6,205 pairs held at least 66 such plates and 90 plates of the 48 New Mexico pairs that the laptop had run.** None was in the first 600. The list was made again without them and without every plate that our fixed orders could have reached (2,551 plates in all). That is why it has 5,466 pairs. For the first practice runs we no longer know every plate that was asked; some further plates of the list *could* have been, each only for a small square around a practice place.
- Harvard, the pairs of this plan: only their plate records (dates, positions, exposure times, archive depth). No image and no measurement.
- Harvard, plates outside the list, for checks of the records (25 December; `records_rule.txt`, `unsolved_seen.txt`): a sample of 50 plates, 35 plates of the fresh test of the date rule, 13 plates that the archive never matched to the stars, and the plates of the tests for trailed stars and of the gate (T186 and other used pairs). We compared every plate name in those lists with `run_order.csv` on 26 December: none is in it.
- Heidelberg, Bruce double telescope (logs of 22 to 24 December). Scans were downloaded, whole or as strips, of: B7668a, B7669b, B7624a, B7625b, B5440a, B5441b, B9072a, B9073b, B7807a, B7808b, B9435a, B9436b, B9398a, B7666a, B7667b, B4345a. Three more names stand in the logs or in test scripts without a line that says data arrived: B9399b, B4346b, B8290b. **We cannot settle from the logs whether they were opened, so we count them as opened.** None of these 19 is in `heidelberg_list.csv`. One unlisted object on the development pair of 1957 and one on that of 1928 turned out to be fast red stars; nothing unexplained was left on these plates.
- Rainbow test (prism plates of the Hamburg Lippert telescope): the scans of LA01717 and LA01718 were downloaded and LA01717 was measured. Fifteen more plate numbers stand in that arm's logs (LA01132, LA01133, LA01365, LA01425, LA01426, LA01461, LA01462, LA01758, LA01759, LA01761, LA02963, LA02964, LA03634, LA03635, LA04076). **We cannot settle tonight whether a picture or only a record of each was read; we count all 17 as opened.** The same arm fetched small pictures of the Palomar survey and of Pan-STARRS around listed stars; those are not plates this contest allows.
- Other archives, for a check of records (25 December): 9 plates of Hamburg, 9 of Bamberg, Tartu and Potsdam, 3 of the Vatican.
- Hamburg 1 m telescope: the source lists of 18 plates from 1913 to 1939 were analysed by us and published on GitHub on 21 December 2026. That set is left out of this plan.
- Palomar: we have analysed the published lists of Palomar marks, with small pictures from the scanned Palomar surveys, and made that work public. Palomar plates are not allowed in this contest and none is used.
- Other private searches (reply clock, rows of Palomar flashes, odd transits, laser lines, drifting planets): **one line for each, saying what it opened, is not written yet. We could not complete it from the logs on the day of posting; it is filled in at the freeze.** None of them is covered by this plan or uses its error budget.

## 9. Dates, failures, changes
- **Order of days**, counted from the start of the run (the start is the day after the freeze):

| what | how long | latest day |
|---|---|---|
| search | see table below | no new pair after 24:00 UTC of day 14 |
| N fixed and posted; pictures made | hours | 15 |
| main viewing, two viewers | 1 to 2 days | 18; hashes of answers, basis and zones posted; then the secret is shown |
| main round of the public random number | | 19, 12:00 UTC (fallback round: 22, 12:00 UTC) |
| archive nights (up to 500 shifted matches: 25 to 125 hours) and "all nights" for survivors | 1 to 7 days, runs beside | 26 |
| hidden flashes: 80 copies searched, second viewing, their archive nights | 2 to 5 days | 28 |
| final numbers | | 30 |

  All dates follow from the day the run starts. That day is not known when this is posted, because the freeze waits for the contest's reviewers and for the registration of the checksum. The calendar dates and the two round numbers are written into the freeze entry.
  - **Comments, then the freeze** (*changed in 6.4;* until 6.3 this was a fixed period of seven days). The plan is posted. After that the contest's invited reviewers comment on the method, and anybody else may comment too. **The rules may change only until the sample's checksum is registered with the contest.** Each change is posted with its date, its reason, who asked for it, and the new SHA-256 of the rules. If a change touches the statistic or the checks, its simulations are run again and posted first. **At that registration everything freezes:** this text, the list of pairs, the program list (`CODE_SHA256`), the labelled hash of the secret, the dates and the round numbers, in one freeze entry. **Before it no plate of the list is asked for, opened or downloaded.** The run starts the day after. Whatever comes later is answered, but changes nothing. *The checksum we register* is the SHA-256 of `run_order.csv` given above, together with the SHA-256 of `CODE_SHA256`. If a comment leads us to change the list of pairs, the new list and its new checksum are posted before the registration.
- **How long the search takes.** The laptop gets a ceiling of 90 degrees C: at 90 all searches stop where they stand and no new pair starts, below 83 they go on; heat is read about every 2 seconds. The same on battery, or if the clock falls below half of its nominal value. (Without a ceiling the chip runs at its own limit of 99 to 100 degrees and does 59 pairs an hour, measured on 40 used pairs. That pace is not used.) With the ceiling: about 34 pairs an hour (212 used pairs in 378 minutes, 4 searches at once, another program beside them), so 18 / 44 / 62 hours for 600 / 1,500 / 2,100 pairs. *Changed on 26 December (decision of the lead after a test on the laptop, four runs in turn):* the ceiling of 90 degrees is not used in the contest run; the program's own ceiling is set to 104 degrees (`run.py --laptop --hot 104`), so the laptop's own control sets the pace. Measured on used pairs: 48.2 and 48.1 pairs an hour that way, 35.4 and 35.3 with the ceiling of 90; 24 of 24 results were identical. So 2,100 pairs take about 44 hours of search, not 62. Stopping a search changes no result: it has no time limit and asks nobody, because all star lists are fetched before the run. *Tried on the laptop on 26 December with one used pair (`same_result.py`):* without pauses 234 seconds, with 65 pauses 1,183 seconds, the result the same. The line delivers about 36 pairs an hour at 75 Mbit/s, so **the search sets the pace**, and the line is only a little faster (17 / 42 / 58 hours). Not in it: waits that Harvard asks for. The search has 14 days.
- **From the start to the final number**, by number of pairs (`days62.py`; low to high: the high end has 13.5 pairs an hour, less than half of the measured pace, and everything else slow). The date of the public number is fixed, so fewer pairs do not bring the result much sooner.

| pairs | 600 | 1,500 | 2,100 | 3,000 | 4,000 | 4,688 |
|---|---|---|---|---|---|---|
| pictures, both viewers | 2,384 | 5,864 | 8,135 | 11,317 | 14,612 | 16,860 |
| shifted matches sent to the archive | 0 | 5 | 13 | 31 | 61 | 89 |
| search ends, day (latest 14) | 0.7 to 1.9 | 1.8 to 4.6 | 2.6 to 6.5 | 3.7 to 9.3 | 4.9 to 12.3 | 5.7 to 14.5 |
| viewing ends (18) | 1.5 to 3.4 | 3.0 to 7.0 | 4.0 to 9.4 | 5.5 to 12.9 | 7.1 to 16.8 | 8.2 to 19.4 |
| archive nights end (26) | 1.5 to 3.4 | 3.0 to 7.1 | 4.1 to 9.5 | 5.6 to 13.3 | 7.3 to 17.4 | 8.4 to 20.4 |
| hidden flashes end (28) | 20.5 to 23.5 | 20.5 to 23.5 | 20.5 to 23.5 | 20.5 to 23.5 | 20.5 to 23.5 | 20.5 to 24.4 |
| **final number** (30) | 21.0 to 24.5 | 21.0 to 24.5 | 21.0 to 24.5 | 21.0 to 24.5 | 21.0 to 24.5 | 21.0 to 25.4 |
| fits | yes | yes | yes | yes | yes | only at the fast end |

- **What it needs.** Search: 930 MB, about 5 minutes of one processor core and 1.5 GB of memory per pair; 560 GB for 600 pairs, 1.4 TB for 1,500, 2 TB for 2,100; 75 GB for the copies. `run.py` keeps one downloader ahead of the search, with a buffer on disk. Archive nights, for true matches, hidden flashes and at most 500 shifted matches: 20 to 120 requests and 3 to 15 minutes for each. All nights: up to 340 requests, half an hour to an hour per survivor. One request at a time.
- **Manners towards Harvard.** We use the public service as it is offered, without having written first (Nick's decision). One machine, one address, one request at a time. If the server answers "too many requests" (429), all workers wait as long as it says, and at least 1, 2, 4, 8, 16 minutes. After six such answers in a row everything stops for at least 24 hours. We never use a second machine, address or route to get round a limit. Every 429 is logged (`archive_429.log`), and no pair counts as failed because of one (`polite.py`, `test_429.py`). If Harvard writes to us or asks for money, everything stops and Nick is told first.
- **Archive slow or silent.** Each request is tried four times. After two silent requests in one run the step saves and stops, and goes on at least 6 hours later. A picture that fails in two runs counts as "plate not usable". If the archive step is not finished on the last day, open matches count as undecided. If the all-nights step is not finished, nothing is called "found".
- **A viewer drops out.** Half answers are hashed and never opened. A new viewer does that whole half.
- **The gate before every freeze** (rule of 25 December; `gate_run.py`). One pair that was used before goes end to end through exactly the programs that are to be frozen, on the computer that will do the run: download, search, sealed result, once as an ordinary pair and once as a planted copy; then, as if one of its spots were a survivor, the photos of jackets and glass and the pictures of 1 degree are fetched. The pair is T186, one of the pairs that served to design the program. Without a passed gate `freeze.py --final` stops; if one program changes afterwards, the gate is run again. The same holds for every hidden practice. *Why:* all our tests were green, but a test for trailed stars (since dropped) had only ever seen pictures in memory, never an opened scan. The search of version 6.2 would have given up every real pair.
- **A fault in the program.** The line is one posted, timed event: **the hash of the main answers** (part 6, step 2). Until then nobody, and no program, has linked an answer to a match.
  - *Before that entry:* the fault may be mended if no rule in this text changes. The old and the new hash and the reason are posted before it. The seed keeps the hash of the first program list.
  - *After that entry:* the result of the program as it was is reported as it came out, the mended one next to it. "Found" and "ruled out" need both. The same holds for a fault noticed after that entry even if the tally has not been made.
  - The tally itself is posted too, with its time and the hash of its file, before the second viewing begins.
- **Everything here freezes at one moment** (part 8). Any later change of a rule makes a new version. Nothing found or ruled out under a new version is a "found" or "ruled out" of this plan.

## Appendix A. X and X5, enough to work them out again (`limit.py`)
**Of each pair i** (from the search, `basis.csv`): A = outer area in square degrees; T = hours that both shutters were open; t = the longer of the two exposures in minutes (1.3 x shared minutes if the archive has none); L = limit = depth of the worse plate - 0.3.
- *Outer area:* 6,000 random places in the common circle of the pair; the share that lies within 1 degree of the 6th nearest usable matched star on both plates, for plate 2 also after every shift; x area of the circle.
- *Depth of a plate:* listed Gaia stars at least inside the measured region are sorted into steps of 0.25 magnitudes from G = 8 on. A star is found if a spot lies within 20 arcsec (scaled) of its place. Depth = middle of the faintest step in which at least half are found. So it moves in steps of 0.25, and its error from that alone is about 0.07 magnitudes. *L only sets where the band lies.* What a flash of a given brightness does is measured by planted flashes in the same scale. So an error of L shifts the band and does not multiply X. An error of the *brightness scale* does: 0.1 magnitudes are a factor 1.10 at slope 0.43. It is in X5.
**Rate**, for a third of the marks real, per magnitude, square degree and hour, at slope b and star magnitude m:
> r(b,m) = R b ln(10) 10^( -b (P - (m - s)) )
R = 107,875 / 502.4 / 36 / 3 = 1.988 (marks / hours of Palomar exposure / square degrees of a field / a third). P = 20.0 - 2.5 log10(47.5 x 60) = 11.363: magnitude 20.0 in 47.5 minutes, as a flash of one second. s = 0.2 + 2.5 log10(60 t): the same step for our plate; 0.2 for the different colour band.
**Open flashes** j of kind k in pair i lie evenly between magnitude 8 and L + 0.5 (star copies 100, the other main kinds 60). g = 1 if the flash was found, passed the automatic checks and showed on none of our own nights; else 0, also if it fell off a scan. With a < 10 own nights, g is multiplied by (1 - e)^(10 - a), e = share of single nights that show something at random empty places. Star copies for which no star was at hand are left out, and g is multiplied by the share of all other flashes of the pair that fell on both scans.
> e(i,k) = A T (L + 0.5 - 8) x mean over j of [ g r(b,m) if m is in the band, else 0 ]
Band: from the larger of 8 and L - 2.2, to L.
**Kept share after the automatic steps:**
> F(k) = H / O, at most 1
> H = sum over hidden flashes of kind k that end Never or undecided after both viewers and the first nights, of A T r(b,m) / (pi q)
> O = sum over all hidden flashes of kind k, of e(i,k) / pi
pi = chance with which its pair was drawn, q = density with which its brightness was drawn (appendix B). A hidden flash brighter than magnitude 8, or without an allowed place, or in a copy given up after three failures, counts 0 in H and with full weight in O.
**Model images** are found more easily than copies of real stars: c = min(1, sum of e(i,S) / sum of e(i,M)) over all pairs, S = star copies, M = model stars; c = 1 for S and M.
> X(k,b) = F(k) c sum over i of e(i,k)
All other kinds take the smallest F of S, U and F.
**X5:** 10,000 draws, generator PCG64 with seed 62, for each slope anew. In each: all pairs are drawn again; the pairs that hold hidden flashes are drawn again with all their hidden flashes together; c is worked out again; X is multiplied by 10^(b z), z normal with width 0.1 magnitudes. X5 = the 5% point (linear between two draws). *Undecided matches* need no factor of their own, because "kept" and "survivor" are the same event.

## Appendix B. The draws from the final seed (`hide.py`)
Generator: numpy's `Generator(PCG64(n))`, numpy 2.4.6; n = SHA-256(final seed as 64 ASCII characters, followed by the 4 characters `plan`), read as one number, big end first. In this order:
1. 60 pairs: `choice(number of pairs, size=60, replace=True, p=w)`; pairs in the order of `basis.csv`; w = A T r(0.36, L), divided by its sum.
2. The list of 600 kinds (S x 300, U x 160, F x 80, L x 10, D x 10, s1 x 15, s10 x 10, s60 x 5, T2 x 5, A2 x 5) is shuffled with `permutation`.
3. For each of the 60 pairs in the order drawn, for each of its 10 flashes: `random()` u for the brightness, d = -log10(1 - (1 - 10^(-0.36 x 2.2)) u) / 0.36 magnitudes above the limit; `random()` x pi for the direction; 1 + 3 x `random()` for the gap; `random((80,2))` for 80 possible places, the first allowed one is used; `integers(2**62)` for its noise. Then `bytes(8)` for the random name of the copy. Density of the brightness: q = 0.36 ln(10) 10^(-0.36 d) / (1 - 10^(-0.36 x 2.2)).
4. The empty copies: `choice` of 20 of the drawn pairs, each pair once in the list, sorted by name, without putting back; for each `bytes(8)`. Two equal names: the program stops (chance about 1 in 6 x 10^15).

Direction from north over east, 0 to 180 degrees. Gap in widths of a star on the wider plate. Place (z, p): distance v from the field centre with cos v = 1 - z (1 - cos R), R = radius of the common circle; direction 360 degrees x p from north over east. Allowed: usable on both plates after every shift, and at least 450 arcsec x pixel factor from every place in `zones.enc` and every other hidden flash of the copy. If none of the 80 is allowed, the flash counts as lost.

**Worked example** (invented secret and round; `python3 hide.py vector` prints it; 60 invented pairs P00 to P59 with weights 1, 2, ... 7, 1, 2 ...):

| | |
|---|---|
| secret (bytes 0 to 31) | `000102030405060708090a0b0c0d0e0f101112131415161718191a1b1c1d1e1f` |
| posted (labelled) hash | `b93dc09186fa9b69632c521358159ad72450d1be59fbf9cb79a8a24a7efaa77a` |
| `randomness` (invented) | `4dbdc2b2b62cb00749785bc84202236dbc3777d74660611b8e58812f0cfde6c3` |
| round (invented) | `123456` |
| chain hash | `52db9ba70e0cc0f6eaf7803dd07447a1f5477735fd3f661792ba94600c84e971` |
| SHA-256 of CODE_SHA256 (invented) | `e21a605296f3b437414d530e640b40285dcefd2d5d5229eb783b238137dd87f4` |
| SHA-256 of basis.csv (invented) | `3a54fba898a8dc9f565a904add855c0e3fa17c7dcf0a193ab718f79fd84ced8b` |
| final seed | `0e6614e592542b52b4e6f203f8ad979f050c777ff5543c1fe2edb4757791f57d` |
| n of the generator | `33665202520747885211196685286328190924132673930483728217226215042761789464455` |
| first copy, pair | `8e1921c5eeca9a63, P37` |
| its 10 flashes: kind, magnitudes above the limit | `F 1.110538, U 0.240647, S 1.844982, S 0.787603, S 1.726790, S 0.043824, S 0.087955, S 1.049593, S 2.100710, S 0.963121` |
| first flash: direction, gap, first place, number for the noise | `0.099139, 3.341969, (0.456468, 0.221434), 1122874476517976245` |
| last (empty) copy, pair | `df03138fcf9830bd, P25` |
| SHA-256 of the whole plan | `4fd209c936c198d8a19d532c4cee613a767a9a0d45c777bb09c80ea4f8f41ce7` |
