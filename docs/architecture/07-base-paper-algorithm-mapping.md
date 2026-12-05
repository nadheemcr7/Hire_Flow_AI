# Base paper algorithm mapping

Primary source: Ajjam and Al-Raweshidy, Information Sciences 724, article 122728. Page numbers refer to the printed pages of projects-documents/main.pdf.

| Paper location | Reported method | Planned implementation and verification |
| --- | --- | --- |
| §3.1 pp. 6–7 | 660 Glassdoor Data Science postings, 962 resumes across 25 domains, plus simulated cases | Record accessible versions, licenses, counts, deduplication and hashes. Preserve IDs independently of text. |
| §3.2 p. 7 | Remove duplicates, tokenize, remove English stopwords, stem and lemmatize with NLTK. Unigram TfidfVectorizer with L2 normalization. | Baseline preprocessing returns tokens. Fit shared vocabulary and IDF on the declared corpus and transform to sparse rows. Record order, stemmer, lemmatizer, frequency cutoffs and handling of technical tokens as reproduction assumptions. |
| §3.1 p. 5 | Static curated feature weights in [0,1], technical terms such as ETL weighted above generic terms | Version dictionary and default weight. Multiply feature columns by their weights in both document matrices. Exact dictionary and weights require reconstruction. |
| §3.2 Eq. 3 p. 7 | Similarity = dot(A,B)/(norm(A) × norm(B)) | Compute cosine on weighted vectors. Use zero similarity for empty rows and stable ID tie breaks as engineering choices. |
| §3.1 Figs. 1–2 pp. 4–5, Eqs. 1–2 p. 6, §3.3 pp. 7–8 | Select maximum available similarity, retrieve matches for a query. Greedily consume highest-scoring pairs with both endpoints unused. | Return ordered (job, candidate, score) assignments. Test unique endpoints and deterministic ties. Recruiter ranking sorts all applicants within one vacancy without consuming candidates. |
| §§3.4, 4.1–4.4 pp. 8–12 | Compare keyword overlap and domain-weighted scores on simulated and real data. Compare all-MiniLM-L6-v2 as an independent baseline. | Record overlap denominator, model revision, query set and corpus. Recompute domain averages, paired Wilcoxon test and effect sizes where inputs are available. |
| §4.4 Table 4 p. 12 | Precision@10 = relevant retrieved/10. Recall@10 = relevant retrieved/all relevant. Domain membership supplies relevance labels for Data Science and Hadoop. | Store per-query ranked IDs and denominators. Report measured outcomes separately from paper values. |
| §§5.6–5.7 p. 14 | Domain concentration, proxy labels and limited contextual modeling constrain generalization. | Report uncertainty and deviations. Greedy assignment need not maximize total similarity. Ontology discussion supplies context for future work. |

PDF/DOCX extraction and per-vacancy application ranking are product integration choices. SBERT hybrid scoring and passage evidence belong to Phase 2.
