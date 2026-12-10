# PROMPTS.md

## AI-Assisted Development Log — TrustVault

This document records AI assistance used during development.

Each entry includes the prompt, generated output, issues identified, developer corrections and validation.

---

### Entry 1 — 2026-12-06: Flask Project Setup

**Prompt:**

Help me initialize a secure document-sharing application using Flask, PostgreSQL, Supabase Storage, HTML, CSS and JavaScript.

**AI-generated output:**
- Flask project structure.
- Application factory.
- Dependency list.
- Initial development server.

**What was wrong:**

The initial application was only a connectivity test. Authentication and document security were missing.

**Developer correction:**

Created the project structure, configured the virtual environment, connected PostgreSQL and initialized Flask extensions.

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

Successfully registered users and tested login.

**Related commit:** `edf75a5`

---

### Entry 3 — 2026-12-08: Document Authorization

**Prompt:**

Implement document sharing with separate view and download permissions. Every document request must verify authorization on the server.

**AI-generated output:**
- Document sharing routes.
- Permission records.
- View and download endpoints.
- Revocation functionality.

**What was wrong:**

Hiding the download button in the frontend was not sufficient. The server needed to reject unauthorized direct URL requests.

**Developer correction:**

Added server-side ownership and active-permission checks to document access and download routes.

**Validation:**

Automated authorization tests were added. Unauthorized and revoked access requests were tested.

**Related commit:** `6eb15cb`

---

### Entry 4 — 2026-12-08: Tamper-Evident Audit Trail

**Prompt:**

Implement an append-only audit trail that records document actions and detects changes to previous audit records.

**AI-generated output:**
- Audit log model.
- SHA-256 hash chain.
- Previous hash and entry hash fields.
- Database immutability triggers.

**What was wrong:**

Existing audit records needed hash backfilling before the chain could be verified.

**Developer correction:**

Created a backfill script, installed PostgreSQL triggers to prevent audit updates and deletions, and created an audit verification script.

**Validation:**

Audit verification reported:

`AUDIT CHAIN VALID — 49 records verified.`

**Related commit:** `6eb15cb`

---

### Entry 5 — 2026-12-09: View-Only PDF Security

**Prompt:**

Prevent users with view-only permission from downloading the original PDF through the browser's built-in PDF viewer.

**AI-generated output:**

A protected PDF preview using rendered page images.

**What was wrong:**

Initially, the original PDF was returned inline using Flask `send_file`. Chrome displayed its own download toolbar, allowing a view-only recipient to download the original document.

**Developer correction:**

Installed PyMuPDF and implemented page-image rendering. Added a separate protected preview route that checks active permissions on every page request.

**Validation:**
- View-only recipient successfully viewed PDF pages.
- Direct download request returned HTTP 403 Forbidden.
- Revoked recipient received HTTP 403 Forbidden for document access and preview page requests.
- Audit verification passed with 49 records.
- Automated tests: 9 passed.

**Related commit:** `8aa5205`

---

## Development Notes

All AI-generated code was reviewed, tested and modified during implementation. Security behavior was validated through server-side checks and automated tests.

