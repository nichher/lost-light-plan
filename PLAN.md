# Two cameras, one moment: a search for short flashes on 2,100 simultaneous Harvard plate pairs, 1945 to 1953

**Nicholas Hernandez (citizen scientist), with AI assistants. Posted 26 December 2026; corrected 30 December 2026 (version 6.6, what changed: `CHANGES_v6.6.md`). Full rules: appendix `RULES_v6.6.md`. This plan is a short version. Where it says less than the rules, or something else, the rules count.**

**Question.** Were there short flashes of light in the night sky before the first satellite (4 October 1957)?

**Plates.** 2,100 pairs of Harvard plates (4,200 plates, each used once), exposed from 3 January 1945 to 26 December 1953. In each pair two cameras photographed the same sky at the same time. The list is `run_order.csv`; its SHA-256 is `90a5922077526fafe2581867452d17b9ec7639179b251349f177237854951278`. No Palomar plate is used.

**The test in one sentence.** A real flash is on both plates of a pair at the same place and on no other night; a flaw is on one plate; so we count such double spots and compare the count with what chance alone gives when one plate's sky is shifted.

**What the three outcomes would mean.**

| Outcome | Rule in short (exact: rules, parts 3 and 4) | What we would say |
|---|---|---|
| **Found** | V - O is 3 or more, and p is 0.75% or less, both before and after the check on all nights. V = pairs with a double spot that no other night shows; O = pairs without one, but with a spot that exactly one other night shows. One object on several pairs counts once. Spots with too few other nights, or barred by a last check, do not count. p is the larger of two values, one from ranking the shifted skies, one from weights | "light in the sky that we cannot explain". Never more: not an object in orbit, not a satellite |
| **Ruled out** | the lowest 5% end of the finds to expect, if a third of the marks were real, is at least 3.00, 4.74 or 6.30 with 0, 1 or 2 survivors. Every spot that no other night shows, or that has too few nights, is a survivor here | "at most this share of the Palomar marks can be real flashes", a 95% limit, for one brightness law at a time and for the tested band of brightness only. This share is printed for every outcome |
| **Inconclusive** | anything else. With fewer than 600 pairs done there is no result at all | no result. All survivors are shown |

**Honest odds.** Suppose a third of the marks reported on Palomar plates were real flashes. If flashes get common quickly towards faint light (slope 0.43), we would find them in about 51% of cases if they are sharp points, 17% if they are round, and 6% if they look like star images, and **we could not rule a third out whatever we see**. If they get common more slowly (slope 0.30), we would find them almost surely, and with nothing there we could rule a third out in about 99 of 100 tries. Nobody has measured the slope. These odds rest on one rehearsal of the viewers, on plates used before, and are provisional. If unlisted stars that flare rarely are as common as we assume (nobody has counted them), a third could be ruled out in only 48 to 73 of 100 tries.

---

## 1. The plates

**Archive:** the Harvard College Observatory plate collection as scanned by the DASCH project. **Why these:** Harvard often ran two cameras at once. That gives a check that the Palomar survey did not have: a second, independent picture of the same moment.

| Site | Pairs |
|---|---|
| Bloemfontein, South Africa | 963 |
| Oak Ridge, Massachusetts | 438 |
| New Mexico, both cameras at one station | 234 |
| New Mexico, cameras at two stations 15.3 km apart | 465 |
| **Total** | **2,100** |

Every pair shares at least 30 minutes of exposure (the middle pair: 61 minutes).

**How the list was made, from plate records only.** Every pair in the archive that fits the rule was ranked by field and depth. Pairs were taken from the top if neither plate had been touched by us before; 2,551 touched plates were removed first. That gave 5,466 pairs. Then one fixed rule struck 778 of them for faulty records (365 of the first 2,100), and the next pairs moved up:

| Reason a pair was struck | of all 5,466 |
|---|---|
| The archive never matched a plate to the stars | 566 |
| Plate made for focus, adjustment, prism, multiple exposure, or similar | 84 |
| A plate begins before the previous one in its camera ended | 53 |
| Date unclear or untestable | 50 |
| Time is a placeholder (local midnight) or in daylight | 18 |
| The two dates need different corrections | 7 |

`struck.csv` names each one. 4,688 pairs remain usable; we search the first 2,100 in fixed order and never more. 

**What we had seen of these plates.** No scan and no picture of a plate on the list is on record in any of our logs. Two exceptions we must name:

- In our first practice runs we asked for small squares (20 arcmin) of other plates around practice places, and we no longer know every plate that was asked. Some plates of this list could have been among them. If any record shows that a survivor lies in such a square on one of its own plates, it cannot count for "found"; it stays in the limit. The chance is small and exists only for a survivor in one of the twelve practised pairs' fields; we state no number, because one input of the formula was not written down (`DISCLOSURE.md`, point 2).
- For another search we downloaded Harvard's ready-made brightness lists of two known stars (Wolf 28, BD+20 2465) and of the six comparison stars picked near them — nine lists of eight stars — on 24 December. They very probably hold those eight stars' brightness on some of these plates (the two target stars lie in the common field of 237 and 145 of the 2,100 pairs). By our work log only counts were read (how many exposures in the plate records cover each star, and 5 and 1 comparison stars); no brightness was looked at, and the lists stay sealed until our results are posted. As long as nobody has read them they can point to no new spot, and a survivor within 45 arcseconds of any of the eight stars cannot count for "found"; no pair is taken out for them. The comparison stars are named in `DISCLOSURE.md`.

*(The first version of this plan said that no image and no measurement had been opened. That was too strong.)* Everything we had seen is listed in `DISCLOSURE.md`, complete as far as our logs and programs reach, plus our word that nothing else was opened; that list is not a proof. The search program refuses all plates of the list until the run starts.

## 2. Aims

1. To test whether star-like flashes exist that are on two simultaneous plates and on no other night.
2. If none is found, to state how large a share of the reported Palomar marks could still be real flashes, with the brightness law named each time.
3. To publish every candidate, every shifted match, every planted flash and all code, so others can redo it.

**What we do not test:** whether flashes avoid Earth's shadow, and whether they follow nuclear tests. Our plates are much shallower than Palomar's. This plan asks only whether such flashes exist at all on independent plates.

## 3. Methods (they freeze with the freeze entry, see "What happens next")

**What counts as a transient (candidate).** The contest asks for points seen on a single exposure only. With two cameras we can ask more: the point must be on both plates of one moment and on no plate of another night.

- A new star-like spot on both plates: at least 2.5 times the local noise, at least 0.3 magnitudes brighter than each plate's depth, 0.4 to 1.7 times the size of that plate's stars, and length to width at most 2 (or what 95% of that plate's own stars stay below).
- The two places agree within 30 arcseconds. *Why 30:* cameras follow the sky imperfectly, so a flash can sit anywhere along a short star trail; 30 keeps 94% of planted short flashes, 15 kept 66%.
- No catalogued star (Gaia) within 45 arcseconds.
- For the two-station pairs, a nearby object is seen from two sides, so the second spot may lie along a computed line. Everything farther than about 5,000 km is kept.

**Checks.** The automatic checks and the two viewers treat real, shifted and planted matches in the same way and order. The other nights do not, on purpose: shifted matches go to the archive all together or, if they are more than 500, not at all, and then each counts as a chance hit; the check on all nights and the last checks are made for real matches only. Each of these differences makes "found" harder, none makes it easier (rules, parts 2 and 3). The checks: glow of a bright star, a displaced star image, galaxies, known variable stars, planets, asteroids and comets, repeated second images of bright stars, and then other nights. A spot seen on two or more other nights is a lasting object and is out. Seen on exactly one: "Once". On none of at least 10 usable nights: "Never". Each surviving true match is then asked on up to 180 usable nights, and the photographs of the plate jackets and of the glass are read to confirm date and time. Known asteroids and comets are asked for on the recorded interval and on the same interval exactly 24 hours before and after, at JPL and at SkyBoT, with the same thresholds and failure rules on all three; a hit, or any required answer still missing after 24 hours, means the survivor cannot count for "found" but stays in the limit (rules, part 2, point 3). One on a plate that is dated wrong by more than a day is not excluded, and we say so with every survivor that counts for "found".

**Study sample:** the true matches of the 2,100 pairs.

**Control samples:**
- *Shifted matches.* The sky of the second plate is turned by 999 fixed small amounts (`shifts.csv`) and matched again. If this gives more than 20,000 pictures to judge, the first 599 are used, for everything; that is decided before anybody judges a picture. This measures how often flaws and noise coincide by chance on these same plates. *Why:* it needs no model of flaws.
- *Other nights.* The same place on plates of other nights separates stars that vary from one-time events.

**Normalisation.** For "ruled out" we need the number of flashes to expect. We take the Palomar count that our rules use (107,875 marks in 502.4 hours of exposure, on fields of 36 square degrees), suppose a third are real, and convert brightness: a one-second flash that leaves a magnitude 20 mark in a 47.5-minute Palomar exposure has magnitude 11.4 while it lasts. Expected finds = sky area (square degrees) × hours × rate (flashes per square degree and hour) × the share of planted flashes that our whole chain finds. The step in colour between the Palomar plates and ours (0.2 magnitudes) is assumed; the limit allows for an error of 0.3 magnitudes. *Why planted flashes:* they measure our losses on the real plates instead of assuming them. The rate depends on the slope, which is unknown, so each limit is printed for slopes 0.16, 0.30, 0.43 and 0.60. We claim a limit only for the brightness band where flashes were planted (from each pair's limit to 2.2 magnitudes brighter).

**Decision numbers.** "Found" needs p of 0.0075 or less. Our whole error budget for a false "found" is 0.01; the rest is not spent. Limits are 95% limits: with 0, 1 or 2 survivors the expected number must reach 3.00, 4.74 or 6.30.

## 4. The analysis and its controls

| Control | What it guards against |
|---|---|
| 999 (or 599) shifted matches | chance coincidence of flaws; gives the p-value |
| Wrong nights (up to 180 per survivor) | variable stars and other lasting objects |
| Open planted flashes, 550 per pair | measures what the program finds, per pair |
| 600 hidden planted flashes in 60 copies of pairs, plus 20 empty copies | measures the loss at the viewers and later steps; their places are drawn only after the main answers are locked |
| Secret seed mixed with a public random number (drand) that does not exist when the main answers are locked | nobody can fit answers to the planted places, as long as the operators of drand are honest and nobody changes the files on our own machine before the lock |
| Two blind viewers | each sees one plate only, a tiny picture, random name and turn; both must say yes |
| Stop rules | see below |

**Order of work.** Search all pairs, sealed; fix and post N, the number of pairs done; two viewers judge true and shifted spots mixed together; post the hashes of their answers, of the table of exposures and of the places to keep free; the secret is shown at least an hour before the public random number (if not, 32 zero bytes take its place); the public random number comes out on day 19 (a second one, on day 22, counts only if no valid copy of the first is known); hidden flashes are planted and judged in a second viewing; other nights; final numbers. About 30 days from the start. **The secret has not been made yet.** It is made by Kitty just before the freeze.

**Stop rules.** Fewer than 600 pairs done: no result. Never more than 2,100. No new pair after day 14. While the search runs, nobody sees any find or count. If a viewer fails the consistency test twice, nothing can be called found. If fewer than half of the expected asteroids turn up on the plates, we claim nothing. If the answers are not locked before the public random number, there is no limit and no "found".

**How the method may shape the result.**
- *The viewers lose real flashes.* They are AI sessions, and they were tested once, on plates used before. In the rehearsal they passed 30 of 60 planted flashes: sharp 16 of 19, round 9 of 21, star-like 5 of 20. They passed 14 of 181 chance matches. This is the largest weakness of the plan.
- *Rare flaring stars* in no catalogue look exactly like a flash. If there are 10 of them for every 600 pairs, each showing on one night in 50 (an assumption), a false "found" could happen in up to about 3.9% of cases. Our 0.75% covers chance matches, not these. That is why "found" only ever means unexplained light.
- *Crowded sky is excluded,* and flashes within 45 arcseconds of a star are lost.
- *Two cameras on one mount* can share a guiding slip. Bright stars then get faint tails on both plates. This is likely in 24 pairs and possible in 233. A last check asks about such lines for every survivor; it can only remove finds.

## What we state openly

**Earlier work on plates.** For building the method we searched 240 other Harvard pairs (226 usable) and 60 pairs from 1966 to 1975 (59 usable) and found no flash. 48 more New Mexico pairs were run as well. Their plates and every plate we used as an "other night" are excluded. We opened about a hundred further Harvard plates outside the list, and 21 plates of Hamburg, Bamberg, Tartu, Potsdam and the Vatican, to test the archives' records. We analysed source lists of 18 plates of the Hamburg 1 m telescope and published that; this set is left out. We opened 16 to 19 Heidelberg plates and up to 17 Hamburg prism plates for tests that are not part of this plan; they are named in `DISCLOSURE.md`. That list is now complete as far as our logs and programs reach, plus our word that nothing else was opened — it is not a proof — our unrelated private searches included. Nicholas has published analyses of the Palomar marks on GitHub, none peer reviewed. He is not a member of VASCO, an organiser or a judge.

**An AI does much of the work.** The rules and programs were written by Claude (an AI by Anthropic), which also runs the search. A second AI, called Kitty in the rules, attacks the rules and keeps the secret seed. Nicholas is the only human. He decided the size of the list and when to post, and he owns the machines, so he could open anything. Most other decisions on the rules were made by the AI that leads the work. The two viewers are separate Claude sessions, not people.

**Faults in the records.** In a sample of 50 Harvard plates, something in the record was wrong or missing on 10. Several New Mexico cameras carry dates one day off. Our date rule was right on 17 of 17 plates it could decide in a fresh test, which still allows up to 16% wrong. A whole night dated wrong in every camera cannot be seen.

**Faults of our own.** We found and mended several program faults before posting; the change logs list them. One hidden practice ended void through our mistake. A second one was planned and then cancelled; it was not made and will not be made. After the first posting our own checker found more faults, among them a program that compared the seed values only with files on our own machine. All are named in `CHANGES_v6.6.md`.

**No outside check yet.** Nobody outside the team has checked the rules or the code. We ask reviewers to attack them.

**What happens next.** Comments are open. The sample's checksum is registered with the contest only when all of this holds together (the one definition is in the rules, part 9): nothing covered there (rules, plan, disclosure, programs, lists, commands, shares, the reviewer list) has changed, by even one byte, for 72 hours since the last posted change notice; every invited reviewer named by the organisers has commented on the version as it now stands, or 7 days have passed since that same last change, whichever comes first; and every comment posted before the registration has a posted answer before the registration, with no closing hour. Any change starts both clocks again and voids a registration already made. After the registration we post **one freeze entry** under this plan. It holds all hashes, the commands, the hash of the secret seed, the dates and the evidence for the clocks, the reviewers and the answers (the one list is in the rules, part 9). **The time of that entry is the freeze.** The run starts at 00:00 UTC of the next day. Before that, no plate on the list is asked for, opened or downloaded. After it nothing changes.

**A question to the organisers.** How do we register the sample's checksum, and may we do so as soon as every invited reviewer has commented on the version as it stands, the 72 hours have run out and every comment has its answer? We would like to start the day after.

**Full rules, list of pairs and programs:** https://github.com/nichher/lost-light-plan (SHA-256 of `RULES_v6.6.md`: `e057969755cb5908f047ee81061911ffbf48cb61ddb0d36d4bef8607833bb6c2`)
