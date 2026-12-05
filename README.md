# HireFlow AI

HireFlow AI is a final-year B.Tech Computer Science project for explainable resume-to-job matching. Candidates will be able to create profiles, upload resumes, apply for jobs, and track their applications. Recruiters will be able to post jobs, rank applicants, and review the resume evidence behind each match. Recruiters make the final hiring decisions.

## Project status

Milestone 1 provides registration, session authentication, role-specific workspaces and Django administration. Matching and evaluation follow the recruitment workflows in later milestones.

## Research plan

| Phase | Scope |
| --- | --- |
| 1. Reproduce the baseline | Implement text preprocessing, domain-weighted TF-IDF, and cosine similarity. Keep per-job applicant ranking separate from the paper's greedy one-to-one assignment across jobs and candidates. Reproduce the keyword and Sentence Transformer comparisons where feasible. |
| 2. Evaluate the proposed approach | Combine the baseline with Sentence-BERT (SBERT) and requirement-level resume evidence to rerank candidates. Show supporting passages and flag missing or unsupported requirements. Compare the resulting rankings against the Phase 1 baselines. |

The base paper is *AI-driven semantic similarity-based job matching framework for recruitment systems* by Mohammed-Hassan Ajjam and Hamed S. Al-Raweshidy, published in *Information Sciences* 724 (2026), article 122728. [Read the paper](https://doi.org/10.1016/j.ins.2025.122728).

## Planned stack

React, TypeScript, and Vite for the frontend. Django REST Framework and PostgreSQL for the backend. Redis and Celery are planned for background processing. The baseline will use scikit-learn.

## Local development on macOS

Use Python 3.12, Node 20.19 or later and npm. From the repository root:

```sh
python3.12 -m venv .venv
.venv/bin/pip install -r backend/requirements.lock
npm ci --prefix frontend
```

Keep the shared configuration in the root `.env`. On a new checkout, copy `.env.example` to `.env` and supply a random Django secret and the URL-encoded database password locally. Use the Supabase session pooler on port 5432 with SSL required. Django uses the dedicated `hireflow` schema. On a new database, inspect the schemas and create that application schema before reviewing and applying migrations. The current development database is already migrated.

```sh
.venv/bin/python backend/manage.py migrate --plan
.venv/bin/python backend/manage.py runserver 127.0.0.1:8000
```

In a second terminal run `npm --prefix frontend run dev -- --host 127.0.0.1` and open http://127.0.0.1:5173. Use the same hostname throughout. Create a candidate or recruiter account in the browser. To provision an administrator, run `.venv/bin/python backend/manage.py createsuperuser`. The API health endpoint is `/api/v1/health/`.

## Verification

```sh
.venv/bin/pytest -q
npm --prefix frontend run build
npm --prefix frontend test
```

Browser tests use locally installed Google Chrome and a disposable SQLite database. Backend unit tests also use SQLite. Validate hosted PostgreSQL migration status separately with `.venv/bin/python backend/manage.py migrate --check`.

## Next milestone

Implement profiles and organization membership, then published jobs, versioned private resumes and applications. Verify that only recruiters belonging to the hiring organization can review an application or change its status. [Phase 1 architecture and acceptance criteria](docs/architecture/09-phase-1-milestones.md)
