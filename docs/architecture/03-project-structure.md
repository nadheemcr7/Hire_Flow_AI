# Project structure

The root holds README, ignore rules and shared environment configuration. backend/config owns routing and settings. backend/accounts owns the custom user and session endpoints. frontend/src owns the sign-in form and role workspaces. docs/architecture contains design decisions. projects-documents and dated kickoff notes preserve the research record.

backend/recruitment owns the profile, organization, vacancy, document and application models in one Django app. The parse_resumes management command runs alongside the API and web client. research/baseline will accept text and IDs independently of Django. research/benchmarks and research/experiments will compare implementations. datasets/README.md will record provenance and licenses when data is acquired.
