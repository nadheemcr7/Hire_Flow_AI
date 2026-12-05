# Milestone 2 development log

The recruitment app extends the existing account model through foreign keys. Profile records use typed relational entries. An organization membership grants local permissions independently of platform administration.

Publishing or editing a job freezes the complete job and requirements in a revision. Submitting an application pins that revision and one ready resume version. The recruiter reviews the submitted version even after a candidate uploads an update. Private reviewer notes use a separate endpoint from candidate-visible timeline reasons.

The development parser uses a PostgreSQL queue and row locks. A worker processes one file per transaction. An interrupted transaction leaves the file queued. Failed extraction records an error and accepts a new upload. The worker shares Django storage with the API. No Redis instance or object-storage credentials are required locally.

## Demonstration

1. Register a recruiter, create a company and publish a Python Developer vacancy with mandatory Python experience.
2. Register a candidate, edit the profile, upload a labeled resume and wait for ready status. Open Explore Jobs and apply.
3. Upload a second file under the same label. Open My Applications to inspect the original version and event history.
4. In Pipeline, choose the vacancy, move the applicant through Under Review to Shortlisted, and record a private note. The candidate sees the stage and public reason.
5. A second organization has an independent applicant list. Both the application and its download enforce this scope on direct requests.

## Verification

The development Supabase schema received two additive Django migrations. The first creates the recruitment tables. The second enforces chronological profile entries and valid salary ranges.

The check command runs seven Django tests, TypeScript compilation, a Vite production build and three Chrome journeys. Browser tests use the root development launcher with separate ports, SQLite and temporary private storage. The full journey writes a recruiter pipeline screenshot into the ignored frontend/test-results directory.

## Milestone 3 input

For each authorized application, read revision.snapshot for the submitted vacancy requirements and version.text for the selected resume. Preserve the version digest, extraction tool version, job revision and preprocessing configuration alongside each future score. Scope per-job ranking to that job's applicants.
