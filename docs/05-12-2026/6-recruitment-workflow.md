# 6. Milestone 2 recruitment workflow

Commit `9b4a5f4` delivered professional profiles, organization teams, job publishing, private resume versioning and extraction, applications, stage history and reviewer notes. Two additive migrations were applied to Supabase. The database-backed parser joined the existing development command. Resume files use private local storage for development.

Seven backend tests, three Chrome journeys and the frontend build passed. The browser journey verified that a shortlisted application still referenced resume version 1 after version 2 was uploaded. A second company could not retrieve the application, and the candidate could not read private notes. The launcher was exercised on spare ports because the default ports were occupied.

Next, Milestone 3 can consume the submitted job revision and selected resume text for baseline scoring. [Implementation and acceptance evidence](../development/milestone-2.md)
