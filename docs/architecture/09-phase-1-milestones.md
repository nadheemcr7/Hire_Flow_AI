# Phase 1 milestones

1. Foundation: a clean install migrates, both servers start, candidate and recruiter registration/login work, admin access is restricted, and tests pass. Verify hosted DB separately.
2. Recruitment: a candidate applies with a versioned resume to a published vacancy. An authorized recruiter advances it and the candidate sees the event. Cross-organization reads fail.
3. Baseline: deterministic preprocessing, domain-weighted TF-IDF, cosine scores and per-job ranking pass independent fixture tests.
4. Evaluation: reproduce greedy assignment and benchmark keyword and Sentence Transformer models on versioned datasets. Persist inputs and results.
5. Integration: recruiter triggers a batch, follows progress and reads stored results. Benchmark the 1,000-resume target, publish limitations, then tag the verified baseline.

Milestone 3 delivered per-job weighted TF-IDF ranking, versioned run history and the recruiter matching view. Milestone 4 can reuse the independent baseline module and frozen configurations for assignment and comparison experiments.

Milestone 4 delivered a separate greedy assignment module, four measured retrieval methods, duplicate sensitivity analysis and a platform-admin experiment dashboard. The next milestone is the verified Phase 1 integration, full-document processing benchmark and release report. Human annotation is a separate follow-up with a documented template.
