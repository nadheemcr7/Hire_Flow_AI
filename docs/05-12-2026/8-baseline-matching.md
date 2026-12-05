# 8. Milestone 3 baseline matching

Reviewed the pinned application inputs, existing parser queue, and paper sections 3.1–3.4 and 4.4. Build recruiter ranking on submitted job revisions and resume versions with one shared sparse vocabulary per run. Preserve the separate research assignment experiment for Milestone 4. Store the corpus manifest and configuration before dispatch so retries and historical results use the original inputs.

Implemented an independent NLTK/simplemma tokenizer and lemmatizer, unigram TF-IDF and sparse weighted cosine. Introduced run/result tables, a job-locked submission manifest, tenant-scoped endpoints and a recoverable database worker claim. Unprocessable inputs retain a result row with a reason and no score.

The six-applicant Chrome journey passed, including pagination, search, version preservation and access denial. With two published vacancies, the older recruitment test selected both Apply buttons. Scoped the test action to its Python Developer vacancy. Continued this entry on resumption, following the repository logging instruction.

Added the recruiter Matching view with status, history, filtering, pagination, source revision, protected resume download and configuration inspection. Applied additive migration recruitment.0003 to the hosted hireflow schema and verified no pending migrations. The full check passed 11 backend tests, TypeScript/Vite build and four Chrome journeys. The existing single launcher started the API, web server and worker for the browser suite.

Verified persistence separately in a temporary local PostgreSQL 14 cluster. The first integration test used an outer test transaction, which the worker's connection cleanup invalidated. Switching that test to real transaction boundaries fixed it. The PostgreSQL run passed and the temporary server stopped.

The [worked example](../../backend/baseline/example.json) produced 0.9701425001 and 0.2425356250 as predicted. One local engine-only run processed 1,000 short synthetic pairs in 0.070 seconds after imports. These inputs shared a three-token job and used short, numbered resume sentences. Full-length document and end-to-end throughput measurements remain ahead.

Next, review the baseline choices in the [research mapping](../architecture/07-base-paper-algorithm-mapping.md) and build the separate Milestone 4 assignment and held-out evaluation harness.
