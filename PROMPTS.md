# PROMPTS.md

## AI-Assisted Development Log — TrustVault

This document records AI assistance used during the development of TrustVault.

Each entry includes the prompt, AI-generated output, issues identified, developer corrections, validation results, and related Git commits.

---

### Entry 1 — 2026-12-06: Flask Project Setup

**Prompt:**

Help me initialize a secure document-sharing application using Flask, PostgreSQL, Supabase Storage, HTML, CSS, and JavaScript.

**AI-generated output:**
- Flask project structure.
- Application factory.
- Dependency list.
- Initial development server.

**What was wrong:**

The initial application was only a connectivity test. Authentication and document security were missing.

**Developer correction:**

Created the project structure, configured the virtual environment, connected PostgreSQL, and initialized Flask extensions.

**Validation:**

Flask development server started successfully.

**Related commit:** `a4c411d`

---

### Entry 2 — 2026-12-07: Authentication

**Prompt:**

Implement user registration and login with secure password hashing and server-side session management.

**AI-generated output:**
- Registration and login routes.
- Password hashing.
- Flask-Login integration.

**What was wrong:**

Initial authentication needed additional testing and audit integration.

**Developer correction:**

Configured password hashing and session handling, and added login/logout audit events.

**Validation:**

Successfully