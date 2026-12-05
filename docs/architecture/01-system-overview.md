# System overview

Candidates submit a specific resume version to a vacancy. Recruiters review applications within their organization. Administrators manage access and operational health. Django owns authorization and transactional writes. The React client calls same-origin versioned JSON APIs. PostgreSQL stores structured data. Private object storage will hold documents.

In Milestone 5 a committed run queues a Celery task through Redis. Workers batch sparse matrix operations and persist progress and results. A unique run/input key makes retries idempotent. Recruitment workflows continue during worker outages. Benchmark 1,000 resumes per job and record hardware, latency and peak memory.
