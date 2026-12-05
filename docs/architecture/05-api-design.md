# Api design

All paths use /api/v1/ and trailing slashes. Milestone 1 exposes GET health/, GET session/ (user or null and CSRF cookie), POST register/, POST login/, POST logout/ and GET workspace/<role>/. Send the CSRF cookie value as X-CSRFToken on writes. Login takes {"username":"alex","password":"…"} and returns {"username":"alex","role":"candidate"}. Registration also takes role. Validation errors use HTTP 400, invalid login uses 401, and forbidden requests use 403.

## Recruitment API

Collection lists use page-number pagination with 12 results and the keys `count`, `next`, `previous` and `results`. Jobs, versions and applications support `search`. Jobs support `status` and applications support `job` and `stage`. Set `ordering=id` or `ordering=-id` for oldest or newest first.

| Path under /api/v1/ | Methods and contract |
| --- | --- |
| summary/ | GET returns role-scoped database counts. |
| profile/ | GET own profile with entries and completion. POST partial profile fields such as headline and location. |
| entries/, entries/{id}/ | POST a typed education, experience, skill, project or certification record. GET, PATCH or DELETE owned records. |
| organizations/, organizations/{id}/ | GET memberships' organizations. POST name and optional company details. PATCH company settings as owner/admin. |
| organizations/{id}/team/ | GET roster. POST username and role to add/update an existing recruiter. DELETE with username to remove a member. |
| jobs/, jobs/{id}/ | GET scoped vacancies. POST organization, title, description and optional requirements. PATCH editable fields. Supplying requirements replaces the full ordered list. |
| jobs/{id}/transition/ | POST status published or closed. |
| versions/, versions/{id}/ | POST multipart file and label. GET version metadata including status and extracted text. |
| versions/{id}/download/ | GET authorized file attachment. |
| applications/, applications/{id}/ | POST job and version IDs. GET includes the pinned revision, selected version, stage and public events. |
| applications/{id}/transition/ | POST stage and optional candidate-visible reason. |
| applications/{id}/candidate_profile/ | GET the applicant's current profile within an accessible application. |
| applications/{id}/notes/ | GET private notes or POST text as a member of the receiving organization. |

A job create body can be `{"organization":1,"title":"Python Developer","description":"Build APIs","requirements":[{"text":"Python","category":"Skill","mandatory":true,"position":0}]}`. A successful creation returns HTTP 201 with its ID and draft status. Once published, a candidate can submit `{"job":1,"version":2}` to applications/. The 201 response includes stage Applied and the submission event. A duplicate submission returns 400. Objects outside the current user's scope return 404 or 403.
