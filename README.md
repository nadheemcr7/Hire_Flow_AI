# HireFlow AI

HireFlow AI is a final-year B.Tech Computer Science project for explainable resume-to-job matching. Candidates will be able to create profiles, upload resumes, apply for jobs, and track their applications. Recruiters will be able to post jobs, rank applicants, and review the resume evidence behind each match. Recruiters make the final hiring decisions.

## Project status

The project is at the planning and zeroth-review stage. The application, matching engine, and evaluation are planned work. Setup and run instructions will be added with the first working milestone.

## Research plan

| Phase | Scope |
| --- | --- |
| 1. Reproduce the baseline | Implement text preprocessing, domain-weighted TF-IDF, and cosine similarity. Keep per-job applicant ranking separate from the paper's greedy one-to-one assignment across jobs and candidates. Reproduce the keyword and Sentence Transformer comparisons where feasible. |
| 2. Evaluate the proposed approach | Combine the baseline with Sentence-BERT (SBERT) and requirement-level resume evidence to rerank candidates. Show supporting passages and flag missing or unsupported requirements. Compare the resulting rankings against the Phase 1 baselines. |

The base paper is *AI-driven semantic similarity-based job matching framework for recruitment systems* by Mohammed-Hassan Ajjam and Hamed S. Al-Raweshidy, published in *Information Sciences* 724 (2026), article 122728. [Read the paper](https://doi.org/10.1016/j.ins.2025.122728).

## Planned stack

React, TypeScript, and Vite for the frontend. Django REST Framework and PostgreSQL for the backend. Redis and Celery are planned for background processing. The baseline will use scikit-learn.

## Next milestone

1. Document the Phase 1 architecture, folder structure, database relationships, API routes, and acceptance tests. Map the baseline implementation to the paper's methodology.
2. Scaffold the Django API and React frontend, configure PostgreSQL and initial migrations, and add a repeatable local setup.
3. Implement sign-in and role-based access for candidates, recruiters, and administrators. Verify the setup with initial tests and document how to run it.
