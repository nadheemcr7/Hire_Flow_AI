# Milestone 4 research evaluation

## Evaluation dataset manifest

| Input | Provenance and version | Inclusion |
| --- | --- | --- |
| Job descriptions | Paper reference 22, Rashik Rahman Pritom's [Glassdoor data science postings](https://www.kaggle.com/datasets/rashikrahmanpritom/data-science-job-posting-on-glassdoor), Kaggle version 1. Publisher lists CC0. | Inspected all 660 records in Cleaned_DS_Jobs.csv. Exact title “Data Scientist” maps to Data Science. Exact title “Data Engineer” with “Hadoop” in the description maps to Hadoop. Remove empty and repeated normalized descriptions. 254 Data Science and 8 Hadoop queries qualify. |
| Resume texts | Paper reference 23 names [Gaurav Dutta's Kaggle Resume Dataset](https://www.kaggle.com/datasets/gauravduttakiit/resume-dataset). The original endpoint returned 403. The [public brackozi/Resume copy](https://huggingface.co/datasets/brackozi/Resume/tree/dcac2bd6bda1076ee1e1e7625fc08e77530f40f3) declares MIT on its dataset card. | Snapshot dcac2bd6bda1076ee1e1e7625fc08e77530f40f3 contains 962 rows, including 40 Data Science and 42 Hadoop. These counts agree with the paper. Original Kaggle license, byte identity and the authors' precise query selection remain unverified. |
| Unit-test fixture | Project-authored, CC0 token strings with explicit synthetic binary judgments | Two queries and four documents. Used for arithmetic and end-to-end checks. |

The main run keeps the first occurrence of each distinct normalized resume, yielding 10 Data Science and 7 Hadoop documents. The sensitivity run keeps all 82 rows, including duplicates. Clean text with NFKC normalization, email/URL removal and whitespace collapse. Use case-folded cleaned text for duplicate detection. Job and document IDs encode one-based CSV record numbers in the pinned inputs. Category, employer and record IDs are excluded from scoring. Raw data and annotation rationales stay in ignored local storage. [Included IDs and categories](evaluation-ids.csv)

**Proxy ground truth.** A hit means that the source resume category matches the assigned job domain. Roles can overlap, and the Hadoop query rule explicitly selects for a technology term. The original per-query judgments and manifests were unavailable. No recruiter has reviewed these pairs. The separate [annotation guide and template](annotation-guide.md) support future blinded adjudication.

## Methods and assumptions

| Paper reference | Implementation |
| --- | --- |
| §§3.1–3.3, pp. 5–8 | Score all job/document pairs. For assignment, sort finite pairs by descending score, then by sorted job and document ID. Consume both endpoints at each selection. Rectangular matrices can leave endpoints unassigned. Nonfinite entries are ineligible. |
| §3.4, p. 8 | Keyword score is the fraction of unique normalized job terms found in the resume. The paper leaves the denominator underspecified. Apply the Milestone 3 normalization to both inputs. |
| §§3.1–3.2, pp. 5–7 | Standard and weighted unigram TF-IDF use Milestone 3 preprocessing, vectorizer settings and profile weights. Fit IDF on unique normalized reference resumes, then transform held-out job descriptions. Apply weights to both matrices, L2 normalize and take the dot product. Out-of-vocabulary query terms have zero contribution. |
| §4.4, p. 12 | Evaluate the independent pretrained all-MiniLM-L6-v2 at revision c9745ed1d9f207416be6d2e6f8de32d1f16199bf. CPU inference uses batches of eight, 384-dimensional embeddings, the model's 256-token limit and cosine similarity. Encode distinct raw cleaned texts once per run. |

All methods score the same query and candidate IDs. Code-defined weights and query selection rules were fixed before measuring rankings. No parameters were tuned on these judgments. Equal scores break by document ID. Similarity is a model output, ranking metrics compare that ordering against proxy labels, and timing measures scoring including model loading where applicable.

Precision@K divides hits by K. Recall@K divides by the number of relevant documents. nDCG@K uses binary gains and logarithmic discounts. MRR averages reciprocal first-hit rank over the full list. K must be within the pool. For a query with zero relevant documents, precision is zero and recall, nDCG and reciprocal rank are undefined and excluded from their means. The output includes per-query, per-category and query-macro metrics.

## Measured rankings

K = 10. Each row averages the 262 queries equally. DS accounts for 254 queries, so the macro results largely reflect that domain.

| Method | Precision@10 | Recall@10 | nDCG@10 | MRR | All-82 Precision@10 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Exact keyword overlap | .5340 | .5413 | .6269 | .9809 | .8244 |
| Standard TF-IDF | .6004 | .6066 | .6749 | .9386 | .8298 |
| Domain-weighted TF-IDF | .6084 | .6146 | .6815 | .9370 | .8328 |
| Independent MiniLM | .6107 | .6177 | .6570 | .8927 | .7061 |

Weighting raised deduplicated precision by 0.0080 over standard TF-IDF. MiniLM retrieved slightly more proxy-relevant documents in the first ten on average. Weighted TF-IDF placed these hits earlier overall according to nDCG. Keyword overlap had the highest MRR. On the eight Hadoop queries, keyword precision was .5625, weighted TF-IDF .4750 and MiniLM .5375. Repeated resume texts materially change the apparent ordering of methods.

The deduplicated weighted-minus-keyword mean precision difference was .0744. An exploratory paired percentile bootstrap resampled employer groups with replacement 1,000 times using seed 0, giving an interval of [.0645, .0843]. This describes query sampling variation conditional on the fixed resume pool and labels. Cross-employer dependence, noisy domain proxies and generalization to new resumes are outside that interval.

## Assignment diagnostic

The 262-by-17 evaluation assigns 17 distinct documents. Weighted TF-IDF's greedy assignment had 10 proxy-relevant pairs out of 17. With this rectangular pool the remaining 245 queries receive no assignment. This objective differs from per-job top-ten retrieval.

In a controlled matrix with rows [0.90, 0.80] and [0.85, 0.10], greedy selects the diagonal, totaling 1.00. SciPy's optimal assignment selects the other two edges, totaling 1.65. This counterexample tests the local-choice limitation. The optimal solver comparison is a project diagnostic.

[Machine-readable measured results, timings, input hashes, package versions, per-category metrics and assignment totals](measured-results.json)

## Reproduce

From the repository root, install the optional research dependencies alongside the existing backend. The CLI defaults to an offline model load. Pass --allow-model-download once if the pinned snapshot is missing.

```sh
.venv/bin/pip install -r backend/research/requirements.txt
mkdir -p datasets/m4
curl -fL 'https://www.kaggle.com/api/v1/datasets/download/rashikrahmanpritom/data-science-job-posting-on-glassdoor?datasetVersionNumber=1' -o datasets/m4/jobs.zip
curl -fL 'https://huggingface.co/datasets/brackozi/Resume/resolve/dcac2bd6bda1076ee1e1e7625fc08e77530f40f3/UpdatedResumeDataSet.csv' -o datasets/m4/resumes.csv
export PYTHONPATH=backend
.venv/bin/python -m research.prepare datasets/m4
.venv/bin/python -m research.prepare datasets/m4 --keep-duplicates
.venv/bin/python -m research.runner datasets/m4/1-deduplicated.json --k 10
.venv/bin/python -m research.runner datasets/m4/1-all82.json --k 10
.venv/bin/python -m research.runner backend/research/fixture.json --k 2
HIREFLOW_TEST_MINILM=1 HF_HUB_OFFLINE=1 .venv/bin/pytest backend/research -q
```

The preparer verifies both downloaded byte hashes before reading text. Each run atomically publishes its ID, timestamp, source hash, implementation hash, configuration, scores, rankings, metrics, greedy pairs and elapsed scoring times under research-runs/. Optional model failures appear as unavailable; the CLI saves the other measured methods and exits with status 2. The --lexical-only flag explicitly selects a smaller comparison.

Start the app with npm run dev. A platform administrator can open **Research experiments** to browse local run history, inspect macro and per-job results, and export complete JSON or rankings CSV. Store this directory on persistent private storage when deploying the research dashboard. Research runs never read operational applications or update hiring stages.
