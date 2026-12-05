# 4. Architecture and Milestone 1

The master specification directed development to proceed one milestone at a time. Commit `476f9dd` introduced ten [architecture documents](../architecture/), a Django REST API, React workspaces, session authentication and server-side role checks.

The read-only Supabase inspection preceded creation of the dedicated hireflow schema and application of 19 initial migrations. Three backend tests and two Chrome sign-in journeys passed. A separate hosted authentication check used a rolled-back transaction. Browser verification caught a CSRF origin configuration issue, which was corrected before the commit.

The next product milestone was a complete job application with organization-scoped review. [Milestone criteria](../architecture/09-phase-1-milestones.md)
