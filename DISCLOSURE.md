# What we had seen, opened or asked for before this plan is frozen

*State: 27 December 2026. This list replaces the one in part 8 of the rules of version 6.4. It is part of the freeze: its SHA-256 stands in the freeze entry, and it is a covered thing under the one definition of "change" in part 9 of the rules: the checksum may be registered only after the 72-hour clock and the reviewer/7-day clock there have both run out on it unchanged. It was put together from the work logs and programs of every search. Where they do not settle a point, that is said. That we opened nothing else is our word. This list is therefore complete only as far as those logs and programs reach, plus that word; it is not a proof that nothing else was opened.*

**How the overlap was checked.** On 27 December a program (`overlap.py`) looked through the text files of all our other searches (17,470 files) for any name of the 4,200 plates of `run_order.csv` and of the plates in `heidelberg_list.csv`. It found names only in lists and tables of plate records, in none that records a picture or a scan. Pictures and packed files have no names inside that it could read. It cannot find what was never written down.

## 1. Two corrections of what the plan said on 26 December
1. **"No measurement of any plate on the list has been opened" needs an exception.** For another, private search ("reply clock") we downloaded Harvard's ready-made brightness lists of two nearby stars on 24 December 2026, 08:46 to 08:48 UTC: Wolf 28 (RA 12.297, Dec +5.377) and BD+20 2465 (RA 154.899, Dec +19.870), together with those of the few comparison stars that the program had picked near them. For Barnard's Star the catalog had no entry, so no list came. Such a list has one line for each scanned plate that covers the star, made by Harvard's own program. **It therefore very probably holds brightnesses of these single stars on plates of this plan:** the star lies in the common field of 237 (Wolf 28) and 145 (BD+20 2465) of the 2,100 pairs. The download was sealed at once. The only thing anybody read were counts: 12,557 and 13,344 exposures, 5 and 1 comparison stars. No brightness was looked at. The search was stopped there by its own rule; nothing more was fetched.
   *What it means here:* the lists say nothing about any other place on a plate, and nothing about new spots. A place within 45 arcsec of a listed star can never be a candidate. So these lists cannot point to a find, and no pair is taken out for them. They stay sealed until the results of this plan are posted.
2. **Small squares of some plates of the list could have been asked for in our first practice runs** (point 2 below). The plan did not say so; only the rules did.

## 2. Harvard plates
- **T001 to T240** (226 usable pairs), searched with older rules; eight of them (T006, T018, T020, T032, T033, T035, T037, T039) and ten more (T073, T074, T081, T085, T111, T123, T177, T186, T194, T202) again with later versions of this program. No flash.
- **Two more groups of pairs with those older rules:** 60 pairs of 1966 to 1975, after Sputnik (59 usable), as controls: no flash. 48 more pairs of the New Mexico stations were run on the laptop; they are in no result that we use. And two pairs of 1968 to 1989 for building the first program. None of these plates is in the list.
- **Other-night pictures around places in those pairs:** squares of 20 arcmin from other plates (`used_plates.txt`, `other_night.txt`, `touched_plates.txt`). A first list of 6,205 pairs held at least 66 such plates and 90 plates of the 48 New Mexico pairs. None was in its first 600. The list was made again without them and without every plate that our fixed orders could have reached (2,551 plates in all).
  **What is not known:** for the first practice runs the places are no longer on disk, so we no longer know every plate that was asked. Some further plates of the list *could* have been, each only for one such square around a practice place. No plate for which a request is on record is in the list. *How likely is it that a given survivor lies in such a square?* Twelve pairs were practised on in that way. A square covers 0.11 square degrees, a common field about 2,700, a place was asked on at most 40 of some hundreds of plates. Even with 250 places in each of those fields the chance is about 1 in 1,000 for a survivor in one of them, and none elsewhere.
  *What follows from it, fixed now:* if any log, file or message shows that the place of a survivor was inside a square that we had asked for on one of its own two plates, that survivor **cannot count for "found"** and stays in the limit. This is printed with every survivor.
- **The pairs of this plan:** plate records (dates, positions, exposure times, class, depth in the archive), and the exception in point 1. No scan and no picture is on record.
- **Plates outside the list, for checks of the records** (25 December): a sample of 50 plates, 35 plates of the fresh test of the date rule, 13 plates that the archive never matched to the stars, the plates of the tests for trailed stars, and the used pairs of the gate (T186 and others). None is in `run_order.csv`.
- **Records only, no picture:** a count of cameras and mounts (its program left out every plate of our list by name), a count of simultaneous exposures with Palomar plates, and a list of nights for the rainbow test.

## 3. Heidelberg (Bruce double telescope), logs of 22 to 24 December
Scans were downloaded, whole or as strips, of: B7668a, B7669b, B7624a, B7625b, B5440a, B5441b, B9072a, B9073b, B7807a, B7808b, B9435a, B9436b, B9398a, B7666a, B7667b, B4345a. Three more names stand in the logs or in test scripts without a line that says data arrived: B9399b, B4346b, B8290b. We cannot settle whether they were opened, so we count them as opened. None of these 19 is in `heidelberg_list.csv`. One unlisted object on the pair of 1957 and one on that of 1928 were fast red stars; nothing unexplained was left.

## 4. Other plates
- **Rainbow test** (prism plates of the Hamburg Lippert telescope): scans of LA01717 and LA01718 were downloaded, LA01717 was measured. Fifteen more numbers stand in the logs (LA01132, LA01133, LA01365, LA01425, LA01426, LA01461, LA01462, LA01758, LA01759, LA01761, LA02963, LA02964, LA03634, LA03635, LA04076). We cannot settle whether a picture or only a record of each was read; we count all 17 as opened. The same search fetched small pictures of the Palomar survey and of Pan-STARRS around listed stars.
- **For the check of records** (25 December): 9 plates of Hamburg, 9 of Bamberg, Tartu and Potsdam, 3 of the Vatican.
- **Hamburg 1 m telescope:** the source lists of 18 plates of 1913 to 1939, analysed and published by us on 21 December 2026. That set is left out of this plan.
- **Palomar:** we analysed the published lists of Palomar marks, small pictures and some whole fields of the scanned Palomar surveys, and published part of it. No Palomar plate is used here.

## 5. Our other private searches: one line each
They have their own error budgets. None is part of this plan or uses its 0.01.

| search | what it opened | plates of this plan? |
|---|---|---|
| reply clock (do nearby stars brighten at set dates?) | Harvard brightness lists of two stars and their few comparison stars, sealed (point 1); catalogs | brightnesses of single stars, very probably; not looked at |
| rows of Palomar flashes | published lists of Palomar marks | no |
| odd transits | Kepler space telescope light curves | no |
| drifting planets | Kepler space telescope light curves | no |
| laser lines | public spectra of the Keck telescope; star names at SIMBAD | no |
