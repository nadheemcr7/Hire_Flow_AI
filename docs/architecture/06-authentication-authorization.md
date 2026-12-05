# Authentication authorization

Use Django password validation, session rotation at login, CSRF protection including anonymous writes, and POST logout. Serve frontend and API under one origin. Use HTTPS and secure cookies in deployment. Self-registration permits candidate and recruiter roles. Provision administrators through createsuperuser. Check roles on the server for every workspace request.

Recruitment object permissions combine role with ownership and active organization membership. Verify resume ownership on application creation and authorize every private download. Validate uploads by content and size, deny executable formats, and audit sensitive access. Administrator operational access alone does not grant resume access.

| Actor | Scope |
| --- | --- |
| Candidate | Own profile, resumes and submissions. Browse published active-company jobs. Withdraw active applications. |
| Owner / organization admin | Company settings and team membership. All recruiter operations in that company. Owner membership is permanent. |
| Organization recruiter | Create/edit/publish/close jobs and advance applicants. View submitted resume versions and add private notes. |
| Reviewer | Read company jobs, submitted versions and scoped profiles. Write private notes. |
| Platform administrator | Django administration under the existing account policy. No implicit recruitment workspace access. |

Application progression is Applied → Under Review → Shortlisted → Interview → Offered → Hired. A recruiter may reject from any active stage. A candidate may withdraw from any active stage. Hired, Rejected and Withdrawn are terminal. The API creates timeline events and offers no mutation route for existing events. Notes have a distinct recruiter-only endpoint.
