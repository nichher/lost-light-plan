# What is not public, and why

Every file of `CODE_SHA256` is public in this repository. The files below stood in the draft list of 26 December 2026 (`CODE_SHA256.draft` of version 6.4) and were not public. They are taken OUT of the list; their SHA-256 is given so that nobody can exchange them later without being seen. None of them is read by a program of the contest run (`gate_run.py` looks into the two lists of practice pairs if they are there, and only to refuse those pairs).

| file | SHA-256 | why it is held back |
|---|---|---|
| `PRACTICE_RULE.md` | `aea02913e442325022d485c518b8631a0a28de39ce85ea510985e8bf69e29415` | material of the hidden practices (the one that ended void, and the second one, which was cancelled) and of the rehearsal of the viewers. Its rules. No program of the contest run reads it |
| `RULES_contest.md` | `2141c76024a977c37fa45ad2f0ca2e1e24f9d07aeb7cce659fae2df2196b9b51` | the rules of version 6.3; replaced by RULES_v6.4.md and RULES_v6.5.md, which are public |
| `VIEWER_RULE_B.txt` | `70a9118315ddfd5348adb9945202b91911da390995c48761e3cc4f975c989894` | material of the hidden practices (the one that ended void, and the second one, which was cancelled) and of the rehearsal of the viewers. Rule sheet of a second kind of picture that is not used. No program of the contest run reads it |
| `archive_study.txt` | `cc936ac00e20dd7a10d7e017c9fd795f3d7b5975158a0ae29a39010637a4033e` | printout of an early run of plan_sim.py with the list of version 6.1; replaced by plan_sim_180.txt, which was made again with the final list |
| `cert.pem` | `3febf473af4d041d35ff4c3e960806b2070a24edc67f261c0d95fdd914613324` | certificate of our own computer, to which results are encrypted on their way from the laptop (pack.sh). It says nothing about the method; anybody who uses pack.sh needs a certificate of his own |
| `partners.npy` | `bb2e72483487d18c71118a9f656ccef6b8b29189dfc707425709598a0d62944e` | 600 whole numbers of an early test; no program reads it any more |
| `pick_practice.py` | `b50ab3578c0c7b083c087adc51d733a0c1bad8b8b12869744fbf6561410e7a53` | material of the hidden practices (the one that ended void, and the second one, which was cancelled) and of the rehearsal of the viewers. Choice of its pairs. No program of the contest run reads it |
| `practice.py` | `b1cea5f5d322aac36ad3e23dcabc2328f8f8235964a615d2af95a82c7a22d5b3` | material of the hidden practices (the one that ended void, and the second one, which was cancelled) and of the rehearsal of the viewers. Its program. No program of the contest run reads it |
| `practice_after.py` | `835e901365d667e645eec4efcc21f13ffb0e9587f2f331ccfa8930a52ed8ae0a` | material of the hidden practices (the one that ended void, and the second one, which was cancelled) and of the rehearsal of the viewers. Program of the test after the brightness repair. No program of the contest run reads it |
| `practice_after.txt` | `e41d87914790b3d174fe5238e6ed3f22561b53a144fd9cc24f428dc4997bae24` | material of the hidden practices (the one that ended void, and the second one, which was cancelled) and of the rehearsal of the viewers. Its result; the table is in the rules, part 5. No program of the contest run reads it |
| `practice_copies.csv` | `ad2ddaaf30fa2491a955533d5322536a94210c97afd2e3a00735629d2424f8c4` | material of the hidden practices (the one that ended void, and the second one, which was cancelled) and of the rehearsal of the viewers. Copies of used pairs. No program of the contest run reads it |
| `practice_freeze.py` | `0959e965f1723fd0c3e2799c67397d30fa2fd45b16b629ffc55f6d2cbeb25469` | material of the hidden practices (the one that ended void, and the second one, which was cancelled) and of the rehearsal of the viewers. Program that froze the void practice. No program of the contest run reads it |
| `practice_pairs.csv` | `974ded97c6fddd38e4715ca6276209f1ab83b2caf21dc10ae0de83b28480814e` | material of the hidden practices (the one that ended void, and the second one, which was cancelled) and of the rehearsal of the viewers. Its pairs, all used before. No program of the contest run reads it |
| `practice_reserve.csv` | `4e2b22d294799d0e73f6ec6a22547d76309b2ac6aa607a9996f133d2ee0901c2` | material of the hidden practices (the one that ended void, and the second one, which was cancelled) and of the rehearsal of the viewers. Its reserve pairs. No program of the contest run reads it |
| `test_practice.py` | `abe87827c36433087756c4716b422dba3d553bd4181e2fb7b2ad8dd5f82551cc` | material of the hidden practices (the one that ended void, and the second one, which was cancelled) and of the rehearsal of the viewers. Its test. No program of the contest run reads it |
| `viewer_practice.py` | `1b171346c8ba16b1328182ec2be125669f5b4ffbc63ab9607a8d01d6e1811803` | material of the hidden practices (the one that ended void, and the second one, which was cancelled) and of the rehearsal of the viewers. Program of the rehearsal. No program of the contest run reads it |
| `viewer_practice.txt` | `828be910731f0d1b3b0bd1e3ef1370ee39d3a21740425a331aee832facf96062` | material of the hidden practices (the one that ended void, and the second one, which was cancelled) and of the rehearsal of the viewers. Result of the rehearsal pair by pair; the sums are in the rules, part 2. No program of the contest run reads it |
| `weak_points.txt` | `4b13fc67d50fc8eaafe5487a743082abbe9d489e4edbc9014b1070b146584331` | working notes of version 6.2 with numbers that no longer hold; what was left of them is in the rules |

**Named in the rules, never in the list, and not public:**

| file | SHA-256 | why |
|---|---|---|
| `heidelberg_list.csv` | `a932ff182dc70c875b25b271a8ad84c081922a9052cdfcba7ff1a540f3a2c298` | list of pairs of another search of ours that is not part of this plan and has not been run |
| `lap_log.txt` | `b06af03f67b17250239d5f3e5b19403749c4d1d5e75d2563a06e6212fcef8570` | notes on single objects in used pairs; the sum is in the rules, part 7 |
| `sample60.csv` | `8ff5102512f15aad6563210df6a3b1738e9d09ee6f04de6697142f3daf1580a3` | the fixed 60 pairs of an older version; not used any more (rules, part 5) |
| `progress.md` | changes daily | our work log; the two lines that matter are quoted in the rules, part 1 |

**Public now, held back on 26 December:** the programs that named folders of our own computers (`plan_pairs.py`, `plate_sizes.py`, `tables.py`, `test_film.py`, `crowd.py`, `skydiff.py`, `rules_compare.py`, `mounts.py`, `mknights.py`, `ext.py`, `unsolved_seen.py`, `heat.py`, `run.sh`, `records/dates_v2.py`, `records/pairs_dates_v2.py`). The folder names are replaced by names that everybody sets for himself (README); nothing else in them was changed for this. Also `viewer_pairs.csv` (used pairs) and the inputs `null_w_inputs.npz` and `lap_sims_inputs.npz`, which hold only running numbers of nights and cameras and expected counts.

**Never in the list, and closed until the results are posted:** keys, the secret seed (it does not exist yet), sealed results and sealed error texts of used pairs, pictures shown to the viewers with their keys, the brightness lists named in `DISCLOSURE.md`, and our work logs, which also hold matters of other projects. The nine sealed brightness lists (two target stars, one of them in two catalogs, and six comparison stars; `DISCLOSURE.md`, point 1) and the plate records for three places lie together in ONE encrypted file, made on 24 December 2026, 08:47:58 UTC, on the computer that fetched them. Its SHA-256 stands here, so that nobody can exchange it later without being seen; it was worked out from the encrypted file, which was not opened: 

| file | size in bytes | SHA-256 |
|---|---|---|
| `data.enc` (the lists) | 7,976,992 | `96e8195f4dd92cde32660feddbc5cc7360144da6258ff574c74eeb5a5a4bb801` |
| `k.enc` (its key, itself encrypted) | 384 | `8cc9076e0aacc861a9ee003438055774d65fd6ab3475eee9b50afe4a7916ecea` |

The hashes of the single lists inside cannot be given without opening the file. By the program that made it, it holds for Wolf 28 one list, for BD+20 2465 two, and one for each of the six comparison stars named in `DISCLOSURE.md`.
