# Testing strategy

Exercise real HTTP session and CSRF behavior, registration validation, role isolation, logout and administrator provisioning. Run backend tests against a disposable database. Use PostgreSQL migration checks and a read-only inspection before touching the shared development instance. Compile TypeScript and run a production build. Smoke test the frontend proxy and session flow.

Milestone 2 tests span two organizations and candidate ownership, upload validation, duplicate submissions and concurrent stage changes. Later algorithm fixtures cover ties, zero vectors and greedy uniqueness. Playwright journeys cover profile → application → recruiter review. Record benchmark inputs, environment and measured results.

Milestone 2 fixtures create disposable users, organizations, documents and database rows. The API suite checks object ownership, role restrictions, duplicate submissions, job revisions, historical resume selection, malformed files, valid and invalid stage transitions, withdrawal and private notes. The Chrome journey uses independent sessions and a real DOCX upload parsed by the worker. Run npm run check from the repository root.

Milestone 3 tests cover token preservation, lemmatization, sparse cosine arithmetic, weight effects, tie ordering, duplicates, invalid inputs, pinned revisions, failed/reclaimed attempts and tenant authorization. Chrome submits six synthetic applicants, starts the real worker, checks ranked results and paging, uploads a newer resume and reopens the original run. The matching integration test uses real transaction boundaries so the worker can close idle database connections between jobs.
