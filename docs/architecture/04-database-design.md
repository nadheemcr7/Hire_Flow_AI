# Database design

Milestone 1 uses Django users with unique usernames, hashed passwords, candidate/recruiter/administrator role and database-backed sessions. Django migrations own application tables.

Recruitment and planned research relationships:
- User 1:1 CandidateProfile. User N:M Organization through Membership, unique on organization/user.
- Organization owns jobs. Each job has editable requirement rows and an immutable JobRevision snapshot of all fields and requirements after each change.
- A candidate account owns labeled resumes. Each Version stores its private object key, content hash, extraction status, extracted text, parser version and completion time.
- Application references candidate, job version and owned resume version. Enforce one application per candidate/job. ApplicationEvent records each transition and actor in the same transaction. Index job/stage and candidate/submission time.
- MatchingRun references job version, versioned AlgorithmConfig and ModelVersion. MatchScore references run and resume version with a unique pair and an index on run/descending score. Freeze the input manifest for replay.
- Experiment owns dataset snapshot, configuration, seed and ExperimentResults. BackgroundTask records attempt, status and progress. Notification belongs to a recipient. AuditLog records actor, action, scoped object and timestamp without resume text.

Phase 2 adds evidence rows joining score, requirement and passage offsets, component scores and versioned explanation reports. Deletion workflows revoke file access and purge private objects and derived evidence according to the retention policy.

Django uses the dedicated hireflow PostgreSQL schema through the connection search path. The hosted database already contains Supabase-managed schemas. Application migrations target hireflow exclusively.

## Implemented recruitment relationships

```mermaid
erDiagram
    User ||--o| Profile : owns
    Profile ||--o{ Entry : lists
    User ||--o{ Membership : holds
    Organization ||--|{ Membership : grants
    Organization ||--o{ Job : publishes
    Job ||--o{ Requirement : requires
    Job ||--|{ JobRevision : records
    User ||--o{ Resume : owns
    Resume ||--|{ Version : versions
    User ||--o{ Application : submits
    Job ||--o{ Application : receives
    JobRevision ||--o{ Application : describes
    Version ||--o{ Application : supports
    Application ||--|{ Event : records
    Application ||--o{ Note : contains
```

Profile entries are typed relational records. A resume label is unique per account, version numbers are unique per resume, and the candidate/job pair is unique. A submission locks its job before validating availability. Stage changes lock the application and append a timeline event within the same transaction.
