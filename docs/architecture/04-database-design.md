# Database design

Milestone 1 uses Django users with unique usernames, hashed passwords, candidate/recruiter/administrator role and database-backed sessions. Django migrations own application tables.

Milestone 2 relationships:
- User 1:1 CandidateProfile. User N:M Organization through Membership, unique on organization/user.
- Organization 1:N Job 1:N immutable JobVersion 1:N Requirement (mandatory/preferred).
- CandidateProfile 1:N Resume 1:N ResumeVersion 1:1 ParsedDocument. Store private object key, content hash and extraction status.
- Application references candidate, job version and owned resume version. Enforce one application per candidate/job. ApplicationEvent records each transition and actor in the same transaction. Index job/stage and candidate/submission time.
- MatchingRun references job version, versioned AlgorithmConfig and ModelVersion. MatchScore references run and resume version with a unique pair and an index on run/descending score. Freeze the input manifest for replay.
- Experiment owns dataset snapshot, configuration, seed and ExperimentResults. BackgroundTask records attempt, status and progress. Notification belongs to a recipient. AuditLog records actor, action, scoped object and timestamp without resume text.

Phase 2 adds evidence rows joining score, requirement and passage offsets, component scores and versioned explanation reports. Deletion workflows revoke file access and purge private objects and derived evidence according to the retention policy.

Django uses the dedicated hireflow PostgreSQL schema through the connection search path. The hosted database already contains Supabase-managed schemas. Application migrations target hireflow exclusively.
