# PROMPTS.md

## AI-Assisted Development Log

This document records the use of AI assistance during the development of TrustVault. Each entry describes the development task, AI-generated suggestions, issues identified, developer corrections, validation and related Git commits.

---

### Entry 1 — 2026-12-06

**Task:** Initial project setup and Flask application.

**Prompt:**

Help me initialize a secure document-sharing application using Python Flask, PostgreSQL, Supabase Storage, HTML, CSS and JavaScript.

**AI-generated output:**
- Suggested project architecture and folder structure.
- Suggested Python dependencies.
- Generated an initial Flask application factory.
- Provided instructions for virtual environment setup and running Flask.

**Issues identified:**
- The initial application was only a basic Flask connectivity test.
- Authentication, database integration and document security were not implemented.

**Developer correction and action:**
- Created the project structure.
- Configured the Python virtual environment.
- Installed dependencies.
- Started and verified the Flask development server locally.

**Validation:** Confirmed that the application started successfully.

**Related commit:** `a4c411d` — chore: initialize TrustVault secure document sharing project

---

### Entry 2 — 2026-12-06

**Task:** User authentication and database integration.

**Prompt:**

Help me implement user registration and login in Flask using PostgreSQL, SQLAlchemy and secure password hashing.

**AI-generated output:**
- Generated user model and authentication routes.
- Suggested password hashing using Werkzeug.
- Provided login and registration templates.
- Suggested Flask-Login session management.

**Issues identified:**
- Database connection configuration required environment variables.
- Authentication needed proper password verification rather than plaintext password storage.
- Database migrations were required to create and maintain tables.

**Developer correction and action:**
- Configured Supabase PostgreSQL connection through environment variables.
- Implemented password hashing and verification.
- Configured Flask-Migrate.
- Created and applied database migrations.
- Tested user registration and login.

**Validation:** Confirmed successful database connection and password-hash storage.

**Related commits:**
- `52a93fd` — feat: add initial authentication pages and database setup
- `edf75a5` — feat: implement user registration and login

---

### Entry 3 — 2026-12-07

**Task:** Private document upload and individual document sharing.

**Prompt:**

Help me implement secure document uploads and sharing in Flask using a private Supabase Storage bucket. Users should be able to share documents with specific registered users using view and download permissions.

**AI-generated output:**
- Suggested document and permission database models.
- Generated upload and sharing route logic.
- Suggested separate document viewing and downloading routes.
- Provided document listing and sharing templates.

**Issues identified:**
- Documents must remain private by default.
- Sharing permissions must be checked for each document request.
- Revoked permissions must not continue granting access.
- View permission must not grant download permission.

**Developer correction and action:**
- Configured a private Supabase Storage bucket.
- Implemented document upload and metadata storage.
- Added individual sharing permissions.
- Implemented separate viewing and downloading routes.
- Added permission revocation functionality.
- Tested document upload and sharing between user accounts.

**Validation:** Successfully uploaded a document and tested sharing with another account.

**Related commit:** `6eb15cb` — feat: implement document sharing and tamper-evident audit logging

---

### Entry 4 — 2026-12-08

**Task:** Server-side authorization and access control.

**Prompt:**

Review the document-sharing authorization logic. Ensure that unauthorized users cannot access documents by changing document IDs or URLs, that revoked users lose access immediately, and that only document owners can share or revoke permissions.

**AI-generated output:**
- Suggested ownership checks.
- Suggested active-permission validation.
- Suggested separate view and download authorization.
- Suggested owner-only sharing and revocation checks.

**Issues identified:**
- Authentication alone does not establish document access rights.
- Document IDs and URLs must not be treated as authorization.
- View-only users must not be allowed to use the download endpoint.
- Revoked permissions must be checked against the current database state.

**Developer correction and action:**
-