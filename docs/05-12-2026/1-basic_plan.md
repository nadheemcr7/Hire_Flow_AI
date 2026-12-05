# **HireFlow AI 2.0 — Complete Final-Year Project Development Blueprint**

A six-month, research-oriented AI recruitment platform built from scratch

Yes. **We will start HireFlow AI completely from scratch**, with a new architecture, database, frontend, backend and AI processing system.

This time, we will not build a basic resume-upload website with a matching-score dashboard.

We will build **HireFlow AI 2.0: An Explainable, Skill-Aware and Agentic Recruitment Intelligence Platform** — a substantial full-stack engineering and applied AI research project suitable for a final-semester B.Tech CSE project.

Our goal is to make the project demonstrate six months of genuine engineering depth through its architecture, algorithms, workflows, experiments, testing and documentation. We should not add unnecessary features purely to make it appear complicated.

Final project vision

# **One platform. Two user workspaces. Multiple AI engines. Explainable decisions.**

**Candidate intelligence**

Career profile, resumes, applications, job discovery and skill-gap guidance

**Recruiter intelligence**

Job creation, applicant pipelines, matching reports, screening and human review

**Hybrid AI engine**

TF-IDF, domain weighting, SBERT, requirement evidence and reranking

**Recruitment AI assistant**

Tool-based analysis and conversational exploration of recruitment results

## **1. What will make this a higher-end project?**

We will build four important layers rather than concentrating only on the user interface.

| Layer              | What we will build                                                                 | Engineering depth              |
| ------------------ | ---------------------------------------------------------------------------------- | ------------------------------ |
| Product layer      | Candidate, recruiter and admin workspaces                                          | Complete user workflows        |
| Backend layer      | Secure APIs, file storage, application states, task queues and audit logs          | Production-style system design |
| AI research layer  | Multiple matching models, evidence checking, reranking and comparative experiments | Research contribution          |
| Intelligence layer | Agentic recruiter assistant, explanations and analytics                            | Advanced AI integration        |

The platform must not simply ask Gemini to return a score.

**We will implement and measure our own matching pipeline**, using existing pretrained models where appropriate, and use generative AI only where it adds clear value.

## **2. Complete system architecture**

React + TypeScript frontend

Candidate • Recruiter • Admin • AI Assistant

Django REST API

Authentication • Jobs • Applications • Reports • Permissions

**PostgreSQL**

Structured records, evidence, results and audit history

**Private file storage**

Resumes, exports and permitted attachments

**Redis + Celery background workers**

Resume parsing • AI processing • Batches • Notifications

**AI Matching and Evidence Engine**

TF-IDF baseline

SBERT embeddings

Requirement verification

Hybrid reranking

**AI Agent Orchestrator**

Uses approved backend tools to investigate and explain candidate matches

This is a **modular monolith with background workers**, not a collection of unnecessary microservices. It is substantial enough for our research goals while remaining practical for a student development environment.

## **3. The technologies we will use**

| Component           | Recommended technology                               | Reason                                       |
| ------------------- | ---------------------------------------------------- | -------------------------------------------- |
| Frontend            | React + TypeScript + Vite                            | Rich, maintainable web application           |
| UI                  | Tailwind CSS + shadcn/ui                             | Consistent, professional interface           |
| Backend             | Python + Django + Django REST Framework              | Secure business logic and APIs               |
| Database            | PostgreSQL                                           | Relational application and AI result storage |
| Authentication      | Django-based authentication, role permissions        | Controlled candidate/recruiter/admin access  |
| Resume extraction   | PyMuPDF, python-docx and parsing utilities           | PDF/DOCX processing                          |
| NLP baseline        | scikit-learn, NLTK                                   | TF-IDF and text preprocessing                |
| Semantic model      | Sentence Transformers / SBERT                        | Contextual similarity                        |
| Numeric computation | NumPy + SciPy                                        | Scoring and sparse vectors                   |
| Async processing    | Celery + Redis                                       | Handle large processing workloads            |
| AI assistant        | Gemini or another supported LLM                      | Tool-assisted recruiter analysis             |
| Testing             | pytest + Playwright                                  | Backend and end-to-end testing               |
| Local development   | Docker Compose where practical                       | Repeatable environment                       |
| Deployment          | Containerized backend and separately hosted frontend | Deployment flexibility                       |

For storage, we can use **Supabase PostgreSQL and private object storage**, but keep Django as the source of truth for permissions and business operations.

Since the development machine has limited memory, we should choose a lightweight Sentence Transformer and avoid running multiple heavy AI services concurrently.

## **4. What will the actual application contain?**

[Hyrix - AI-Powered ATS for Smarter Hiring](https://images.openai.com/static-rsc-4/e_F0DtPE2C1qgDocz2dDMKfZrxIVV2-XvXNe1NbTkDEy2DHpIG-MGaUXhr52OwiUxjFgzhEeNQfFAl8iCUrKGQJ4NppW-GfgSnK_QSXjOM1d2k7NCr4DvzapVv2kFqr1SKGjQBkYYNeeQu1u1WmW1v0TWd0cGwdkRBTQPwzZJDg?purpose=inline)

[hyrix.ai](https://hyrix.ai/?utm_source=chatgpt.com)

Visual design direction only — not an existing HireFlow AI screenshot.

### **A. Candidate workspace**

A real candidate-facing product rather than just a resume upload form.

Features:

1. Registration, login and profile completion.
2. Education, skills, projects, certifications and experience.
3. Multiple resumes with version history.
4. PDF/DOCX resume upload and parsing.
5. Resume text preview and correction before analysis.
6. Job discovery with filters and search.
7. Personalized job recommendations.
8. Application submission using a selected resume version.
9. Application history and status timeline.
10. Skill-gap guidance with clearly identified missing or unsupported information.
11. Candidate-facing explanations after recruiter-approved decisions.
12. Profile privacy, data export and deletion requests.

### **B. Recruiter workspace**

A complete applicant tracking and decision-support system.

Features:

1. Recruiter registration and organization onboarding.
2. Company profile and team permissions.
3. Job draft, publishing and closure.
4. Structured mandatory and preferred job requirements.
5. Application pipeline with stages such as Applied, Reviewing, Shortlisted, Interview and Hired.
6. Resume search, sorting and filtering.
7. AI matching scores and rankings.
8. Requirement-level evidence reports.
9. Candidate comparison.
10. Batch screening and configurable shortlists.
11. Interview evaluation notes and review assignments.
12. Manual stage transitions and notifications.
13. Recruitment analytics and exportable reports.
14. AI assistant for authorized recruitment questions.

### **C. Admin workspace**

This is a substantial part of building a proper application.

Features include user and organization management, platform health monitoring, queue/job failures, model version tracking, usage analytics, audit logs, security controls and abuse reporting.

Admin access must not automatically grant unrestricted access to private resumes without an appropriate operational purpose.

## **5. Our main research contribution: the Hybrid Recruitment Intelligence Engine**

This is the **most important part of the entire project**.

A polished frontend will make the system presentable, but the research panel will primarily judge what we implement, evaluate and improve over the base paper.

### **The five AI components**

**Engine 1 — Base-paper matching**

Baseline

TF-IDF + domain-specific weighting + cosine similarity.

This gives us reproducible numerical relevance scores using the original paper's approach.

**Engine 2 — Semantic matching**

Pretrained SBERT embeddings + cosine similarity.

This analyzes contextual similarity between job descriptions and resumes.

**Engine 3 — Requirement-level evidence verification**

For each mandatory or preferred requirement, identify supporting resume passages, unsupported claims, missing information and relevant experience.

**Engine 4 — Evidence-aware hybrid reranking**

Combine baseline scores, semantic similarity and requirement evidence to produce a final ranking that can be explained.

**Engine 5 — Agentic recruiter assistant**

A tool-using AI assistant that retrieves authorized candidate information, invokes analysis tools and prepares reports without independently making hiring decisions.

### **Example: How our algorithm differs**

A recruiter needs a Backend Developer with Python, Django, PostgreSQL and at least two years of experience.

Illustrative score comparison

Hypothetical values, not measured project results

TF-IDF baseline

Proposed hybrid

0255075100VikramMeeraArun

Vikram lists more matching keywords, while Meera has stronger supporting work-experience descriptions. Our proposed evidence-aware scoring may therefore rank Meera higher.

The final score could take this form:

\\[ S\_{\text{final}}=\alpha S\_{\text{TF-IDF}}+\beta S\_{\text{SBERT}}+\gamma S\_{\text{evidence}} \\]

The weights will be selected using validation data, not arbitrary assumptions.

We must also consider mandatory requirements separately. A very high semantic score should not hide an unsupported mandatory qualification.

For example, if a job legally requires a particular certification, we should clearly flag it for recruiter verification rather than simply averaging it away.

### **Requirement-level evidence report**

| Requirement         | Evidence status          | Supporting source           |
| ------------------- | ------------------------ | --------------------------- |
| Python              | Supported by description | Project/work history        |
| Django              | Supported by description | Backend development project |
| PostgreSQL          | Listed only              | Skills section              |
| 2+ years experience | Not established          | Dates insufficient          |
| AWS                 | Not evidenced            | No relevant passage         |

The system should return the precise resume text span that supports each finding, with a confidence or review status.

**Crucial:** Evidence in a resume is not external proof that someone possesses a skill. Our system checks documented support and flags uncertainty for human review.

## **6. Do we need ontology?**

We can make ontology a **controlled optional research extension**, rather than a dependency of the entire system.

The architecture can include a skill knowledge base that describes relationships such as:

- `ML` and `Machine Learning` — equivalent terminology.
- `Django` — a Python web framework.
- `Django` and `Flask` — related but different frameworks.
- `PostgreSQL` — a relational database technology.

This is useful for avoiding situations where the system treats all related skills as interchangeable.

We can experimentally compare:

**Hybrid matching without skill relationships** versus **hybrid matching with a lightweight skill knowledge base**.

Only if that improves results should we promote the feature into the final system.

We do **not** need a full OWL/RDF ontology reasoning engine for the initial build.

## **7. How the 1,000-resume screening system will actually work**

This should be one of our final project demonstrations.

**Batch screening pipeline**

Design target

Received

1,000 resumes

Import, parse and validate applications

Initial retrieval

1,000 scored

TF-IDF scores and a semantic retrieval path

Detailed reranking

Illustrative 300

Evidence checks and weighted reranking, with retrieval recall testing

Recruiter shortlist

Illustrative top 100

Configurable shortlist, not automatic rejection of the other 900 applicants

To make this a serious engineering system, batch processing will include progress tracking, retries, error reporting, cancellation, processing logs, duplicate detection and idempotency.

An important evaluation question is whether our initial retrieval stage misses suitable candidates. We will measure that instead of assuming the highest TF-IDF scores always include the best candidates.

## **8. Six-month development roadmap**

24 weeks, organized into eight milestones

**Development timeline**

Phase 1 of 8

1

2

3

4

5

6

7

8

Weeks 1–3

## **Foundation and architecture**

Create a properly structured project from zero.

Product requirements, user flows and UI design system

Monorepo and development environment

Django API and React application

Database schema and migrations

Authentication, roles, authorization and API documentation

CI checks, linting and first tests

Expected deliverable

An authenticated, tested application foundation.

&#x20;PreviousNext phase&#x20;

This is a proposed 24-week schedule, not a claim that the implementation has already begun or that the work has been completed.

### **What counts as a successful final-year submission?**

We should have much more than screenshots:

- A working deployed application with three user roles.
- A documented, testable backend and database.
- Implemented TF-IDF baseline and SBERT-based enhanced model.
- Requirement-level evidence reports.
- A reproducible experimental comparison.
- Tested batch screening with realistic workloads.
- Security, audit and privacy controls.
- A controlled AI recruitment assistant.
- Architecture diagrams, API documentation, test reports and a final research report.

## **9. Database structure — the foundation of a serious project**

We should design the database before writing the main application features.

| Module        | Main tables                                                          |
| ------------- | -------------------------------------------------------------------- |
| Accounts      | `users`, `user_profiles`, `roles`                                    |
| Organizations | `organizations`, `organization_members`                              |
| Candidates    | `candidate_profiles`, `education`, `experiences`, `candidate_skills` |
| Resumes       | `resumes`, `resume_versions`, `parsed_documents`                     |
| Recruitment   | `jobs`, `job_requirements`, `applications`, `application_events`     |
| Matching      | `matching_runs`, `match_scores`, `model_versions`                    |
| Evidence      | `requirement_evidence`, `evidence_passages`, `skill_gaps`            |
| AI assistant  | `agent_sessions`, `agent_messages`, `agent_tool_calls`               |
| Operations    | `background_jobs`, `notifications`, `audit_logs`                     |
| Research      | `datasets`, `experiments`, `experiment_results`                      |

We should track exactly which resume version, job version and model version produced each matching result.

Otherwise, if a candidate updates their resume, we might no longer be able to explain an older ranking.

## **10. How we will make the research genuinely stronger**

We will evaluate more than whether the interface looks good.

**Experiment A — Which matching method works best?**

Compare keyword overlap, domain-weighted TF-IDF, SBERT-only and the proposed hybrid model on the same test examples.

Goal: Determine whether hybrid reranking improves relevant candidate ordering.

**Experiment B — Does the evidence checker work?**

Create examples with supported requirements, missing skills, ambiguous work experience and misleading keyword lists.

Goal: Measure whether retrieved evidence genuinely supports each requirement.

**Experiment C — Can it handle 1,000 resumes?**

Measure total processing time, per-resume throughput, peak memory, failures and retrieval coverage.

Goal: Demonstrate actual scalability rather than assuming it.

**Experiment D — Does each extra component help?**

Compare TF-IDF + SBERT against TF-IDF + SBERT + evidence, and optionally add the lightweight skill knowledge base.

Goal: Identify which components contribute measurable improvements.

This last experiment is called an **ablation study**. It is particularly valuable for a research-oriented final-year project because it shows the contribution of each component.

We also need human-reviewed suitability labels. We cannot establish the quality of our ranking by using its own similarity scores as the only evidence.

For fairness, we should avoid training on historical hiring decisions without assessing their bias, avoid using protected demographic attributes for ranking and keep recruiter decisions human-controlled. Any real candidate data must be handled with appropriate permission.

## **11. Master development prompt**

Below is the prompt I recommend using when we begin implementing the project in a coding environment such as **ChatGPT Work**.

It is designed to establish the complete six-month architecture while forcing development to proceed milestone by milestone rather than generating an enormous, untested codebase at once.

# MASTER DEVELOPMENT PROMPT — HIREFLOW AI 2.0

## Your Role

Act as a senior software architect, full-stack engineer, NLP researcher, machine-learning engineer, database architect, security engineer, UI/UX designer and QA engineer.

We are developing **HireFlow AI 2.0: An Explainable, Skill-Aware and Agentic Recruitment Intelligence Platform**, a research-oriented final-year B.Tech Computer Science engineering project.

This is a completely new project built from scratch. Do not reuse or depend upon any previous HireFlow AI implementation unless explicitly requested.

The objective is to build a substantial, modular, secure, research-driven recruitment application with the engineering depth expected from a six-month academic project.

Do not create merely a frontend dashboard with hardcoded candidate data, fake AI scores or placeholder functionality.

## 1. Main Product Requirements

Develop three integrated workspaces.

**Candidate workspace**

- User authentication and profile management.
- Education, work history, skills, projects and certifications.
- Multiple resumes and resume versioning.
- Secure PDF/DOCX upload and parsing.
- Job search, filters and job recommendations.
- Job applications and status tracking.
- Evidence-based skill-gap guidance.
- Candidate privacy, consent and data controls.

**Recruiter workspace**

- Organization registration and management.
- Job posting and editing.
- Mandatory and preferred job requirements.
- Applicant management and application pipelines.
- Bulk resume screening.
- Candidate ranking, advanced filters and configurable shortlists.
- Explainable candidate reports with resume evidence.
- Candidate comparisons and review notes.
- Recruiter-controlled application decisions and notifications.
- Recruitment analytics.
- Conversational recruitment assistant.

**Administrator workspace**

- User and organization administration.
- Security and audit logs.
- Background task monitoring.
- Model and experiment version tracking.
- System usage and error monitoring.
- Administrative permissions and privacy controls.

## 2. Technical Architecture

Use:

- React, TypeScript, Vite.
- Tailwind CSS and shadcn/ui.
- Python, Django and Django REST Framework.
- PostgreSQL.
- Secure private resume file storage.
- Celery and Redis for background jobs.
- scikit-learn, NLTK, NumPy and SciPy.
- Sentence Transformers for pretrained SBERT embeddings.
- pytest and Playwright for testing.
- Docker Compose for reproducible development where appropriate.

Use a modular monolith with clearly separated Django applications and services rather than unnecessary microservices.

Implement authentication, authorization, input validation, pagination, rate limiting, file validation, logging, error handling and database migrations.

Do not expose private resume content to unauthorized users.

## 3. Base-Paper Research Implementation

The approved base paper is:

"AI-driven semantic similarity-based job matching framework for recruitment systems"

Authors: Mohammed-Hassan Ajjam and Hamed S. Al-Raweshidy.

Journal: Information Sciences, Volume 724, 2026, Article 122728.

DOI: 10.1016/j.ins.2025.122728.

Implement a reproducible baseline using:

1. NLP preprocessing.
2. TF-IDF vectorization.
3. Domain-specific feature weighting.
4. Cosine similarity.
5. Job–resume relevance scoring.
6. Greedy one-to-one matching as a separately testable reproduction of the paper's assignment method.

Distinguish the paper's one-to-one assignment experiment from the application's recruiter-facing many-candidate shortlist.

The paper already evaluates a pretrained Sentence Transformer baseline. Do not claim that introducing SBERT alone is a novel contribution.

Do not claim the paper implements a standalone ontology reasoning engine without implementation evidence.

## 4. Proposed Research Enhancement

Develop an evidence-aware hybrid matching pipeline using:

**A. TF-IDF baseline scoring**

- Exact vocabulary and domain-specific technical relevance.

**B. SBERT semantic scoring**

- Pretrained sentence embeddings.
- Cosine similarity.
- Efficient batch inference and caching.

**C. Requirement-level evidence verification**

- Separate mandatory and preferred requirements.
- Retrieve relevant resume passages.
- Identify supported, partially supported, listed-only, not evidenced and conflicting information where appropriate.
- Distinguish a claim in the resume from externally verified competence.
- Avoid inventing supporting evidence.

**D. Weighted hybrid reranking**

- Normalize component scores.
- Combine TF-IDF, SBERT and evidence support.
- Evaluate different weights on validation data.
- Clearly identify unsupported mandatory requirements.
- Preserve an auditable breakdown of the final ranking.

**E. Explainable reporting**

- Match summary.
- Individual requirement assessments.
- Supporting resume text spans.
- Missing or unsupported requirements.
- Human-readable explanations.
- Model and scoring version information.

Optionally evaluate a small structured skill dictionary or ontology-inspired knowledge base, but do not introduce a complete ontology engine unless experiments justify it.

## 5. Large-Scale Resume Processing

Design a batch-processing pipeline targeting at least 1,000 resumes per job for evaluation.

Include:

- Resume ingestion and text extraction.
- Batch vectorization.
- Sparse TF-IDF representation.
- Cached semantic embeddings.
- Background processing and progress reporting.
- Retries, idempotency, failure handling and cancellation.
- Configurable candidate shortlist sizes.
- Processing time and memory benchmarks.
- Checks that preliminary retrieval does not wrongly exclude relevant candidates.

Do not fabricate performance benchmarks.

## 6. Agentic AI

Introduce one controlled recruiter assistant agent using an appropriate LLM and backend tools.

The agent may:

- Retrieve authorized job requirements.
- Query candidate rankings.
- Compare candidates.
- Retrieve supporting evidence.
- Summarize skill gaps.
- Explain screening results.

The agent must not independently reject candidates, hire candidates, change application statuses or send candidate communications without explicit authorized recruiter action.

Implement tool authorization, audit logs and prompt-injection defenses for untrusted resume content.

## 7. Research and Evaluation

Support reproducible comparison between:

- Keyword-overlap baseline.
- Domain-weighted TF-IDF baseline.
- SBERT-only matching.
- Proposed hybrid scoring.
- Hybrid scoring with requirement evidence.
- Optional knowledge-base enhancement.

Use properly separated training, validation and evaluation sets where applicable.

Prepare human-reviewed job–resume suitability labels.

Evaluate:

- Candidate ranking quality.
- Requirement evidence correctness.
- Retrieval coverage.
- Processing throughput.
- Memory usage.
- Failure rates.
- Fairness risks and limitations.

Include ablation experiments and document negative results.

Do not claim improvements until experiments demonstrate them.

## 8. UI/UX Requirements

Create a premium, professional SaaS-style interface with:

- Consistent typography and spacing.
- Accessible contrast.
- Responsive layouts.
- Light and dark themes.
- Functional navigation and controls.
- Loading, error and empty states.
- Structured data tables.
- Search and filters.
- Candidate comparison views.
- Readable matching explanations.
- Progress interfaces for background screening.
- No hardcoded production scores or deceptive functionality.

The interface should feel like a cohesive, usable recruitment product, not a disconnected collection of mockups.

## 9. Engineering Quality Standards

- Use clean, modular code and typed interfaces.
- Maintain clear service boundaries.
- Use environment-based secrets.
- Provide API documentation.
- Include unit, integration and end-to-end tests.
- Use automated linting and formatting.
- Handle database transactions correctly.
- Track important application and model decisions.
- Include seed data only for clearly identified development/demo environments.
- Keep real candidate documents private.
- Add migration and deployment instructions.
- Never report a feature as implemented unless it works and is tested.

## 10. Development Method

Work in phases.

Before coding:

1. Inspect the development environment and available project files.
2. Confirm a feasible architecture.
3. Create a complete requirements specification.
4. Design the folder structure and database schema.
5. Define API contracts and user journeys.
6. Identify the research baseline and test strategy.
7. Establish milestone-based acceptance criteria.

Then begin **Milestone 1 only**:

- Repository scaffold.
- Django backend.
- React frontend.
- PostgreSQL connection.
- Development environment configuration.
- Authentication and role design.
- Initial automated tests.
- Clear README documentation.

Do not attempt to implement every product module in the first iteration.

At the end of each milestone:

- Summarize what is implemented.
- Identify the files changed.
- Run available tests.
- Report failures honestly.
- Show how to run and verify the application.
- List the next milestone.
- Preserve the previously working functionality.

## First Task

Start by producing the detailed architecture, module boundaries, database ER diagram, API plan, repository folder structure, implementation roadmap and Milestone 1 acceptance criteria.

Then, in the coding environment, implement Milestone 1 completely and verify it before continuing.

Build HireFlow AI 2.0 as a serious applied AI research and full-stack software engineering project—not as a superficial demonstration website.

## **12. What exactly should we start with first?**

**We should begin with the foundation, not the dashboard or the AI agent.**

Our first working milestone must establish a clean and reliable project.

## **Milestone 1 — Project foundation**

Start here

Implementation checklist

0/10 completed

Create a new HireFlow AI 2.0 repository

Define backend, frontend and documentation directories

Set up Python, Django and Django REST Framework

Set up React, TypeScript and Vite

Connect PostgreSQL

Create initial account and organization models

Define candidate, recruiter and administrator permissions

Create authentication API and frontend screens

Add environment configuration and Git ignore rules

Add initial test cases, README and run instructions

&#x20;Start Milestone 1

### **My final recommendation**

We should make **evidence-aware hybrid candidate ranking** the main research contribution, build a complete recruitment system around it, and add agentic AI as an advanced integration.

That gives us a strong combination of:

**Full-stack development + NLP + machine learning + applied research + explainable AI + agentic AI + scalable processing + software testing.**

The first step is to build the foundation correctly. Once the authentication, database, application structure and tests are stable, we can progressively develop every major component without repeatedly rebuilding the project.