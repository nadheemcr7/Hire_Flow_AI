# Base paper algorithm mapping

Primary source: Ajjam and Al-Raweshidy, Information Sciences 724, article 122728. Page numbers refer to the printed pages of projects-documents/main.pdf.

| Paper location | Reported method | Planned implementation and verification |
| --- | --- | --- |
| §3.1 pp. 6–7 | 660 Glassdoor Data Science postings, 962 resumes across 25 domains, plus simulated cases | Record accessible versions, licenses, counts, deduplication and hashes. Preserve IDs independently of text. |
| §3.2 p. 7 | Remove duplicates, tokenize, remove English stopwords, stem and lemmatize with NLTK. Unigram TfidfVectorizer with L2 normalization. | Baseline preprocessing returns tokens. Fit shared vocabulary and IDF on the declared corpus and transform to sparse rows. Record order, stemmer, lemmatizer, frequency cutoffs and handling of technical tokens as reproduction assumptions. |
| §3.1 p. 5 | Static curated feature weights in [0,1], technical terms such as ETL weighted above generic terms | Version dictionary and default weight. Multiply feature columns by their weights in both document matrices. Exact dictionary and weights require reconstruction. |
| §3.2 Eq. 3 p. 7 | Similarity = dot(A,B)/(norm(A) × norm(B)) | Compute cosine on weighted vectors. Return a review reason for an empty row. Break score ties by application ID. |
| §3.1 Figs. 1–2 pp. 4–5, Eqs. 1–2 p. 6, §3.3 pp. 7–8 | Select maximum available similarity, retrieve matches for a query. Greedily consume highest-scoring pairs with both endpoints unused. | Return ordered (job, candidate, score) assignments. Test unique endpoints and deterministic ties. Recruiter ranking sorts all applicants within one vacancy without consuming candidates. |
| §§3.4, 4.1–4.4 pp. 8–12 | Compare keyword overlap and domain-weighted scores on simulated and real data. Compare all-MiniLM-L6-v2 as an independent baseline. | Record overlap denominator, model revision, query set and corpus. Recompute domain averages, paired Wilcoxon test and effect sizes where inputs are available. |
| §4.4 Table 4 p. 12 | Precision@10 = relevant retrieved/10. Recall@10 = relevant retrieved/all relevant. Domain membership supplies relevance labels for Data Science and Hadoop. | Store per-query ranked IDs and denominators. Report measured outcomes separately from paper values. |
| §§5.6–5.7 p. 14 | Domain concentration, proxy labels and limited contextual modeling constrain generalization. | Report uncertainty and deviations. Greedy assignment need not maximize total similarity. Ontology discussion supplies context for future work. |

PDF/DOCX extraction and per-vacancy application ranking are product integration choices. SBERT hybrid scoring and passage evidence belong to Phase 2.

## Implemented baseline v1

| Paper method | Executable mapping | Reproduction choices |
| --- | --- | --- |
| §3.2, p. 7, English preprocessing | `baseline.engine.preprocess` | NFKC, case folding, whitespace cleanup and duplicate-line removal. NLTK regex tokens preserve C++, C#, .NET and Node.js. REST API contributes two unigrams. Use scikit-learn's English stoplist and simplemma's bundled English lemmatizer. Optional NLTK Snowball stemming follows lemmatization and defaults off to preserve technical vocabulary. |
| §3.2, p. 7, TF-IDF | `baseline.engine.rank` | One shared vocabulary fitted to distinct normalized, processable job and resume documents in the frozen run. Raw term counts, smoothed IDF, unigrams, L2 norm, minimum document frequency 1, maximum 100%. Each duplicate still gets its own result. |
| §3.1, p. 5, feature weighting | `baseline/profiles.json` | After TF-IDF, multiply each sparse column by the configured weight and L2-normalize again. General IT uses 1.0 for Python, ETL and NLP, 0.8 for Scrum, 0.25 for project and management, and 0.5 for unlisted features. Uniform assigns 1.0 throughout. These are engineering choices subject to evaluation. |
| §3.2 Eq. 3 and §3.3, pp. 7–8, cosine relevance | `rank` and `recruitment.matching.process_one` | Compute row-wise sparse dot products for the paired normalized vectors in batches of 128. Descending score determines rank with ascending application ID as tie-breaker. Disjoint vocabularies score zero. Empty or unusable inputs receive a review reason and a null score. |

The frozen job text contains its title, description, experience, education and structured requirement texts. Each applicant is scored against the revision attached at submission. A job edit can therefore produce a ranking with several reference revisions. The UI exposes each row's revision. Scores are corpus-relative. Adding applicants can change IDF even for a fixed job and resume.

The exact tokenizer rules, duplicate policy and weight dictionary were underspecified in the paper. The profile names, numeric weights and defaults above describe this implementation. Runs retain the configuration, library versions and pinned inputs. To reproduce a historical run use the corresponding implementation version and dependency lockfile. For held-out evaluation in Milestone 4, declare the experimental split and fit the vocabulary and IDF on the permitted training/reference corpus before transforming held-out queries. The operational per-job fit serves a different evaluation setting.

Run the synthetic worked example from the repository root:

```sh
PYTHONPATH=backend .venv/bin/python -m baseline backend/baseline/example.json
```

The three distinct documents are “Python project”, “Python” and “Project”. Both terms have equal IDF. The weighted job vector has component ratio 1 to 0.25. Its cosines with the two single-term resumes are approximately 0.970143 and 0.242536. With uniform weights both equal 1/√2. These values check the arithmetic.

Milestone 4 implements the §3.1 greedy assignment, §3.4 keyword comparator and §4.4 two-domain ranking comparison. The research report records the actual dataset versions, proxy rules, evaluation denominators and measured outcomes. [Research evaluation](../research/milestone-4.md)
