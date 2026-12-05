# HireFlow AI

HireFlow AI is a final-year B.Tech Computer Science project for explainable resume-to-job matching. Candidates will be able to create profiles, upload resumes, apply for jobs, and track their applications. Recruiters will be able to post jobs, rank applicants, and review the resume evidence behind each match. Recruiters make the final hiring decisions.

## Project status

Candidate and recruiter workspaces support professional profiles, team membership, job publishing, versioned resume uploads, applications and human review. Django administration handles platform accounts.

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
npm ci
npm ci --prefix frontend
```

Keep the shared configuration in the root `.env`. On a new checkout, copy `.env.example` to `.env` and supply a random Django secret and the URL-encoded database password locally. Use the Supabase session pooler on port 5432 with SSL required. Django uses the dedicated `hireflow` schema. On a new database, inspect the schemas and create that application schema before reviewing and applying migrations. The current development database is already migrated.

After the one-time setup, start the API, web server and resume parser from the repository root in one terminal.

```sh
npm run dev
```

Open http://127.0.0.1:5173. The terminal labels each process `api`, `web` and `parser`. Press Ctrl+C to stop all three processes. If an earlier development session is running, restart it after updating the Python dependencies so the worker loads the matching engine. Create a candidate or recruiter account in the browser. To provision an administrator, run `.venv/bin/python backend/manage.py createsuperuser`. The API health endpoint is `/api/v1/health/`.

## Verification

```sh
npm run check
```

Browser tests use locally installed Google Chrome and a disposable SQLite database. Backend unit tests also use SQLite. Validate hosted PostgreSQL migration status separately with `.venv/bin/python backend/manage.py migrate --check`.

## Recruiter matching

Open **Matching**, select a published vacancy with applications and choose **Run matching**. The development worker scores the original submitted resume against each application's job revision. Recruiters can inspect prior runs, filter rankings, read candidate profiles and download the submitted version. Scores describe baseline lexical relevance. [Algorithm and worked example](docs/architecture/07-base-paper-algorithm-mapping.md)

## Next milestone

Milestone 4 delivered independent keyword, TF-IDF and MiniLM comparisons, greedy assignment, an administrator research dashboard and a human annotation workflow. Milestone 5 will verify the integrated Phase 1 release and benchmark end-to-end screening. [Research results and reproduction commands](docs/research/milestone-4.md)

## Resume processing

Uploaded files live under the git-ignored root media directory using generated names and restrictive filesystem permissions. Downloads go through Django session authorization. Development uses Django FileField storage on the local machine. A deployment needs shared private storage accessible to both the API and parser. The development worker polls the database for queued uploads and records ready or failed status. Scanned image-only PDFs require a text-based replacement.
