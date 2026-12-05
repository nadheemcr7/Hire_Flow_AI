# Human relevance annotation

The current experiments use domain proxies. This workflow prepares a separate human-reviewed dataset. The [blank CSV template](annotation-template.csv) contains the required fields.

1. Select a manageable job and document pool before viewing model results. Freeze its JSON and split development from final evaluation at the job level. Keep near-duplicates and related postings in the same split. Preserve opaque document IDs and record the pool selection rule.
2. Generate a shuffled pair list. Give two authorized reviewers the same redacted job and resume texts and independent copies of the blank list. Hide source categories, proxy labels, model scores, ranks and the other reviewer's decisions.
3. Judge role relevance using job responsibilities and evidence in the submitted text. Enter 1 when the resume gives concrete evidence relevant to core duties, and 0 when the evidence does not establish relevance for this review. Missing information concerns the document. Avoid inferring personal abilities or using protected attributes. Mark ambiguous cases “unsure” during independent review.
4. Use pseudonymous reviewer IDs. Record a short rationale referencing a job requirement and an experience or skill in the text. Keep rationales free of names, contact details and verbatim private resume material.
5. Measure agreement on independent ratings before reconciliation. Report counts, disagreements and the treatment of unsure pairs. An adjudicator reviews disagreements and records one final binary decision per pair. If ambiguity cannot be resolved, revise the evaluation pool explicitly and document exclusions before scoring.
6. Keep working CSVs and adjudication notes under ignored local datasets/. The importer requires a matching source hash, a unique complete Cartesian pool, nonempty reviewer and rationale fields, and a final 0 or 1. It emits a separately versioned dataset. Only pseudonymous IDs and numeric outcomes enter experiment reports.

From the repository root:

```sh
PYTHONPATH=backend .venv/bin/python -m research.annotations datasets/m4/1-deduplicated.json datasets/m4/blind-pairs.csv
# After independent review and adjudication
PYTHONPATH=backend .venv/bin/python -m research.annotations datasets/m4/1-deduplicated.json datasets/m4/human-v1.json --adjudicated datasets/m4/adjudicated.csv
PYTHONPATH=backend .venv/bin/python -m research.runner datasets/m4/human-v1.json --k 10
```
