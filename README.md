# Two cameras, one moment

Plan for Project Lost Light: a search for short flashes on 2,100 simultaneous Harvard plate pairs, 1945 to 1953. Nicholas Hernandez, with AI assistants.

**Status: version 6.6, open for comments, not frozen.** No scan or picture of a plate on the list is on record as asked for. Two things that could touch plates on the list, nine sealed brightness lists of eight stars and small squares that could have been asked for in early practice, are named in `DISCLOSURE.md`. The rules may change only until the sample's checksum is registered with the contest. Each change is posted with its date and reason.

- `PLAN.md`: the plan, posted on ResearchHub on 26 December 2026, corrected on 30 December.
- `RULES_v6.6.md`: the full rules (appendix). `CHANGES_v6.6.md`: what changed since version 6.4, which was public, and what we had said wrongly.
- `DISCLOSURE.md`: everything we had seen, opened or asked for before.
- `run_order.csv`: the 2,100 pairs, in search order. SHA-256 `90a5922077526fafe2581867452d17b9ec7639179b251349f177237854951278`.
- `struck.csv`: the pairs struck for faulty records, with the reason.
- `CODE_FILES.txt`, `CODE_SHA256.draft`: all files that will be frozen. Check them with `python3 freeze.py check`.
- `GATE_RUN.txt`: the record of the passed gate (rules, part 9). `launcher.py`, which starts the programs and must stand apart from them, is in the branch `launcher`.
- `WITHHELD.md`: what is not here, and why. `FREEZE_ENTRY_TEMPLATE.txt`: the form of the freeze entry.
- `SHA256SUMS`: the hash of every file here. `RULES_v6.4.md` and older change lists are kept for comparison, `PLAN_v6.4.md` is the plan as first posted.

**Try the seed recipe:** `pip install -r requirements.txt`, then `python3 hide.py vector` (the example of appendix B) and `python3 test_seed.py`. `python3 test_guard.py` and `python3 test_limit_text.py` need nothing else. Tests that work on saved results of used pairs cannot run here, because those results are sealed.

Programs that made older tables read files of ours that are not here. They look for them in folders that these variables name: `LL_USED` (results of used pairs), `LL_RECORDS` (plate records), `LL_CONTEST`, `LL_SERIES` (table of plate sizes by series), `LL_EXP` (table of exposures).

Not peer reviewed. Comments are welcome under the ResearchHub post or as an issue here.
