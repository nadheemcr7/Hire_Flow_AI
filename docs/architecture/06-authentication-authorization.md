# Authentication authorization

Use Django password validation, session rotation at login, CSRF protection including anonymous writes, and POST logout. Serve frontend and API under one origin. Use HTTPS and secure cookies in deployment. Self-registration permits candidate and recruiter roles. Provision administrators through createsuperuser. Check roles on the server for every workspace request.

Future object permissions combine role with ownership and active organization membership. Verify resume ownership on application creation and authorize every private download. Validate uploads by content and size, deny executable formats, and audit sensitive access. Administrator operational access alone does not grant resume access.
