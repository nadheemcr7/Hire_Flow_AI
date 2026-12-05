# 9. Milestone 4 research evaluation

Reviewed the baseline handoff, sparse ranking engine, paper sections 3.1, 3.4 and 4.4, and dataset citations 22 and 23. The paper uses domain membership as a relevance proxy. Build a research-only runner with frozen inputs, independent methods and a platform-administrator report view. Keep operational candidate rankings and recruitment records separate.

The Glassdoor publisher metadata identifies version 1 and CC0. Several Kaggle endpoints returned HTTP 403 or 404. Check the versioned downloads and license metadata before selecting an evaluation corpus. A pinned MiniLM snapshot already exists on this machine.

The user confirmed no human judgments exist and requested the paper-style proxy evaluation plus an annotation template. Used the versioned 660-row Glassdoor download and the MIT-labeled brackozi/Resume mirror at dcac2bd6. The copy contains 962 rows. The two target domains have the reported 40 and 42 rows, but only 10 and 7 distinct normalized resume texts. Evaluated both pools on 262 unique, rule-eligible postings. All four methods executed with the cached, pinned MiniLM model. Add a blinded annotation workflow and an importer for future adjudicated judgments.

On the distinct-text pool, measured macro Precision@10 was .5340 for keyword overlap, .6004 for standard TF-IDF, .6084 for weighted TF-IDF and .6107 for MiniLM. Weighted TF-IDF led on nDCG@10 (.6815). On the 82-row pool its precision was .8328 versus .7061 for MiniLM. Only 8 of the 262 queries represented Hadoop. The report separates per-query ranking from one-to-one assignments, model timing and label uncertainty. [Results and reproduction guide](../research/milestone-4.md)

Added a shuffled [annotation template and review guide](../research/annotation-guide.md) and an importer that requires a complete, hash-matched, adjudicated set before creating a new human-labeled dataset. The local administrator dashboard shows run history and per-job results and serves CSV/JSON exports after checking platform superuser access. The research suite passed with the real cached encoder enabled. Django checks and hosted migration status passed; no schema changes were required. Five Chrome journeys, including research exports, passed.

The next handoff is Milestone 5 integration verification, full-length processing benchmarks, a Phase 1 report and release tagging after acceptance. Recruiter-reviewed relevance remains unmeasured.

Final verification: npm run check passed 18 backend tests, frontend build and five Chrome journeys. The single opt-in real-model test was skipped by the default command and passed in the explicit offline MiniLM run (eight research tests passed). Verified the checked-in numeric summaries against both saved experiment reports. Generated 4,454 blank annotation pairs under ignored datasets/m4/blind-pairs.csv for the deduplicated pool.
