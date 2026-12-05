Yes. **This is the correct approach for our final-year HireFlow AI project: first reproduce the Elsevier base paper as Phase 1, then implement and evaluate our enhancements as Phase 2.**

We should use your existing GitHub repository, but build a fresh, well-structured implementation rather than reusing the old HireFlow AI code blindly.

The most important thing is that **Phase 1 must actually demonstrate the base paper's methodology**, not just create a recruitment website. Phase 2 must then demonstrate what our enhancements improve.

# **HireFlow AI — Two-phase development strategy**

Phase 1 — Base paper implementation

## **Reproduce the Elsevier research methodology**

Build the recruitment platform and implement NLP preprocessing, domain-weighted TF-IDF, cosine similarity, ranking and greedy one-to-one matching. Reproduce the paper's evaluation where feasible.

Phase 2 — Proposed enhancements

## **Develop HireFlow AI's research contribution**

Introduce SBERT-based semantic matching, requirement-level evidence verification, hybrid reranking, explainable reports and optionally an AI recruitment assistant.

## **1. First, what exactly do we reproduce from the base paper?**

Your approved base paper is:

**AI-driven semantic similarity-based job matching framework for recruitment systems**

*Information Sciences*, Volume 724, 2026. DOI: `10.1016/j.ins.2025.122728`.

I recommend treating the paper as our **technical specification for the baseline**, especially its methodology, datasets, algorithm pseudocode and evaluation sections.

### **Phase 1 technical scope**

| Component                | What we implement                                                        | Base-paper reference |
| ------------------------ | ------------------------------------------------------------------------ | -------------------- |
| Resume and job input     | Structured job descriptions and resume documents                         | Section 3.1–3.2      |
| NLP preprocessing        | Tokenization, stopword removal, stemming/lemmatization and normalization | Page 7               |
| TF-IDF                   | Text-to-vector transformation using scikit-learn                         | Page 7               |
| Domain keyword weighting | Curated technical terms with different weights                           | Page 5               |
| Cosine similarity        | Job–resume similarity computation                                        | Page 7               |
| Ranking                  | Sort job–resume pairs by score                                           | Pages 5–8            |
| Greedy matching          | One-to-one candidate–job assignment                                      | Page 5               |
| Comparison models        | Keyword overlap and pretrained Sentence Transformer                      | Page 12              |
| Evaluation               | Simulated and real data, similarity analysis and ranking evaluation      | Pages 9–13           |

The paper uses **660 job postings and 962 resumes**, along with simulated data. Those are the dataset sizes reported in its methodology, not a guarantee that the downloadable versions remain identical.

**Important:** The base paper discusses ontology, but it does not clearly demonstrate a separate ontology reasoning engine as part of its main algorithm. Therefore, we should not build an ontology merely to claim that we reproduced the paper.

Also, the authors already evaluate `all-MiniLM-L6-v2` as a Sentence Transformer baseline. Our Phase 1 research experiments should account for that, even though SBERT becomes part of the *proposed* matching pipeline in Phase 2.

## **2. What will Phase 1 look like as a working product?**

It should contain more than the algorithms running in a notebook.

**Recruiter interface**

Recruiters create jobs, define requirements, upload candidate resumes or accept applications, run matching and inspect results.

**Candidate interface**

Candidates create profiles, upload resumes, browse jobs, submit applications and view application status.

**Base-paper matching engine**

Processes resumes, computes TF-IDF and domain weights, calculates cosine similarity and stores matching results.

**Research experiment interface**

Runs controlled comparisons of keyword overlap, TF-IDF and the paper's Sentence Transformer baseline.

We should keep two different matching operations:

**Recruiter ranking:** Show multiple applicants for one job, ordered by score.

**Paper reproduction:** Run the original one-to-one greedy matching algorithm across multiple jobs and candidates.

Keeping these separate is important because the original paper's assignment algorithm does not directly correspond to a recruiter viewing the top 100 applications for one vacancy.

## **3. What will Phase 2 add?**

Phase 2 should be built on top of the completed Phase 1 system, without destroying or replacing the baseline.

| Feature                            | Phase 1                         | Phase 2                            |
| ---------------------------------- | ------------------------------- | ---------------------------------- |
| TF-IDF and domain weighting        | Main matching method            | Retained                           |
| Cosine similarity                  | Yes                             | Retained                           |
| Greedy one-to-one assignment       | Research reproduction           | Preserved for comparison           |
| SBERT                              | Independent comparison baseline | Integrated into hybrid matching    |
| Mandatory/preferred skill analysis | Basic job requirement storage   | Evidence verification              |
| Hybrid scoring                     | No                              | Yes                                |
| Resume evidence quotations         | Limited/experimental            | Structured per-requirement reports |
| Explainable reranking              | Basic score explanation         | Main enhancement                   |
| Large batch processing             | Initial functionality           | Performance improvements           |
| AI recruitment assistant           | No                              | Optional advanced module           |

Our central research question will be:

**Does combining TF-IDF, SBERT and requirement-level evidence verification produce better and more explainable candidate rankings than the original TF-IDF method?**

We must evaluate that question rather than assume the answer is yes.

# **4. How do we actually develop it using your GitHub repository?**

I recommend **Codex or ChatGPT Work for implementing and testing the code**, and this conversation for research decisions, architecture reviews, understanding the base paper and planning the next milestones.

**Codex — Best for implementation**

Use your repository as the actual development workspace. Codex can inspect files, implement modules, run tests, fix bugs and work with Git.

**ChatGPT Work — Alternative for substantial implementation**

Work is suited to navigating project files, executing development tasks and producing finished results. It can be useful if you prefer handing off a complete milestone.

**This conversation — Research and technical guidance**

We can continue discussing architecture, designing algorithms, reviewing code and debugging. However, working directly inside your repository is easier in a coding environment.

Because you already have a repository, **we should inspect it before making any changes**.

We need to determine whether it is empty, contains the earlier implementation, or has other code that must be preserved. A fresh project does not mean deleting existing work without checking.

## **5. Recommended repository structure**

```
hireflow-ai/
│
├── frontend/
│   ├── src/
│   │   ├── app/
│   │   ├── components/
│   │   ├── features/
│   │   │   ├── auth/
│   │   │   ├── candidate/
│   │   │   ├── recruiter/
│   │   │   ├── jobs/
│   │   │   └── applications/
│   │   └── services/
│   └── package.json
│
├── backend/
│   ├── config/
│   ├── apps/
│   │   ├── accounts/
│   │   ├── organizations/
│   │   ├── candidates/
│   │   ├── jobs/
│   │   ├── applications/
│   │   └── matching/
│   └── manage.py
│
├── research/
│   ├── baseline/
│   │   ├── preprocessing/
│   │   ├── tfidf/
│   │   ├── weighting/
│   │   ├── similarity/
│   │   └── greedy_matching/
│   ├── benchmarks/
│   └── experiments/
│
├── datasets/
│   ├── README.md
│   └── samples/
│
├── tests/
├── docs/
│   ├── architecture/
│   ├── base-paper/
│   └── experiments/
│
├── docker-compose.yml
├── .env.example
└── README.md
```

When Phase 2 begins, we will introduce research modules for SBERT, requirement evidence, hybrid scoring and explainability.

This makes it possible to compare Phase 1 and Phase 2 without mixing their algorithms together.

# **6. The actual development sequence**

I suggest five milestones for Phase 1 before we begin Phase 2.

1. **Milestone 1 — Repository and project foundation**

   Inspect the current repository. Establish the React frontend, Django backend, PostgreSQL, authentication, roles, migrations, testing and development setup.

   **Deliverable:** A working full-stack foundation.
2. **Milestone 2 — Recruitment platform**

   Build candidate profiles, resumes, recruiter organizations, job postings, applications and status tracking.

   **Deliverable:** An end-to-end recruitment platform without AI matching.
3. **Milestone 3 — Base-paper NLP implementation**

   Implement preprocessing, TF-IDF, domain weighting and cosine similarity with automated unit tests.

   **Deliverable:** A working, independently testable baseline engine.
4. **Milestone 4 — Greedy assignment and model comparison**

   Implement the paper's one-to-one assignment separately, add keyword matching and the original Sentence Transformer comparison baseline.

   **Deliverable:** Reproducible matching experiments.
5. **Milestone 5 — Integration and validation**

   Connect the baseline model to the recruiter interface, support background processing, persist model results and evaluate against reference datasets.

   **Deliverable:** Complete Phase 1 demonstrator with a technical report documenting what was and was not reproduced.

Only after completing these milestones will we activate Phase 2's hybrid matching and evidence-verification features.

# **7. The first prompt to give Codex**

This is the prompt for **starting the project**, not for building all of Phase 1 in a single attempt.

# HireFlow AI — Phase 1 Development Kickoff

Act as a senior full-stack software architect, Django engineer, React/TypeScript engineer, database architect and NLP researcher.

We are starting a new research-oriented final-year B.Tech Computer Science project named **HireFlow AI: An Explainable Recruitment System**.

The project has two major phases:

**Phase 1:** Reproduce and integrate the methodology of our approved Elsevier base paper into a complete recruitment application.

**Phase 2:** Develop our own enhancements using hybrid TF-IDF/SBERT matching, requirement-level evidence verification, hybrid reranking and explainable reports.

**IMPORTANT: Implement Phase 1 first. Do not implement Phase 2 enhancements yet.**

## Approved base paper

Title: AI-driven semantic similarity-based job matching framework for recruitment systems

Authors: Mohammed-Hassan Ajjam and Hamed S. Al-Raweshidy

Journal: Information Sciences, Volume 724, 2026, Article 122728

DOI: 10.1016/j.ins.2025.122728

The actual PDF of this paper must be treated as the primary technical source. Inspect its methodology, workflow diagrams, pseudocode, preprocessing, dataset descriptions, matching algorithm, baseline comparisons, evaluation and limitations before implementing the research modules.

Do not invent missing implementation details. If an algorithm or parameter is underspecified, document the assumption and create a reproducible configuration.

## Phase 1 requirements

Build a complete full-stack recruitment system with:

1. Candidate accounts, profiles and resume management.
2. Recruiter accounts, organizations and job postings.
3. Job applications and application status tracking.
4. Secure resume upload and PDF/DOCX text extraction.
5. Background tasks for resume parsing and matching.
6. NLP preprocessing using the methods described in the paper.
7. TF-IDF vectorization using scikit-learn.
8. Domain-specific term weighting.
9. Cosine similarity scoring.
10. Separate recruiter candidate ranking and research-specific greedy one-to-one assignment.
11. Keyword-based baseline comparison.
12. Pretrained Sentence Transformer as an independent research comparison baseline, matching the paper's experiment where feasible.
13. Research experiment tracking and reproducible evaluation.
14. Secure APIs, permissions, audit logs and automated tests.

## Technology choices

Frontend: React, TypeScript, Vite, Tailwind CSS and shadcn/ui.

Backend: Python, Django and Django REST Framework.

Database: PostgreSQL.

Background jobs: Celery and Redis.

NLP: scikit-learn, NLTK, NumPy and SciPy.

Testing: pytest and Playwright.

Use a modular architecture, clear service boundaries and appropriate documentation.

## Important distinctions

- TF-IDF is the main implemented matching method in the base paper.
- Domain-specific keyword weighting modifies term importance.
- Cosine similarity computes vector similarity.
- Greedy matching uses a one-to-one assignment constraint.
- Ontology is discussed in related/future work and should not be falsely presented as a mandatory implemented component.
- The base paper already compares against a Sentence Transformer model.
- Phase 2 will integrate SBERT into a new evidence-aware hybrid matching method.
- The project must distinguish actual research results from illustrative examples and future plans.

## Immediate task

Before editing any code:

1. Inspect the existing repository and its Git status.
2. Identify existing applications, dependencies and uncommitted changes.
3. Do not delete or overwrite existing files without clearly identifying what would be affected.
4. Propose the final folder structure.
5. Prepare a detailed Phase 1 software architecture.
6. Prepare the database entity relationships.
7. Define frontend pages and API endpoints.
8. Create a base-paper implementation checklist linking algorithms to paper sections.
9. Define Phase 1 development milestones and acceptance tests.

Then begin only Milestone 1: repository structure, development environment, Django/React setup, PostgreSQL, authentication and initial tests.

Maintain clear documentation in the repository so future development continues consistently.

At the end, report:

- Architecture and assumptions.
- Files created or changed.
- Features implemented and tested.
- Commands required to run the application.
- Any remaining issues.
- The next development milestone.

Build real working functionality. Do not use hardcoded matching scores, fabricated benchmark results, or fake implementations.

**When using this prompt in Codex, attach the actual Elsevier PDF.** The paper must be available to the coding environment, not just referenced by its title or DOI.

## **8. What should we do first, right now?**

We have three immediate actions:

1. **Open your existing GitHub repository in Codex.**
2. **Provide the base-paper PDF** (`main(2).pdf`) to that development workspace.
3. **Use the kickoff prompt above** to inspect the repository and establish the Phase 1 architecture before coding the algorithms.

We can keep using this conversation to review each milestone, understand every algorithm, examine the experiment results and plan Phase 2.

**One thing I need next: Send me your existing GitHub repository link.** That will help us determine how to start cleanly while preserving anything important already in the repository.

Our development strategy is now fixed:

**Phase 1 = Reproduce the published research and build the complete baseline system.**

**Phase 2 = Implement, compare and demonstrate our own enhancements.**