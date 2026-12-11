# TrustVault - Security Threat Model

## 1. Introduction

TrustVault is a secure document-sharing application built using Flask, PostgreSQL, Supabase Storage, HTML, CSS, and JavaScript.

It allows users to upload private documents and share them with specific users through controlled permissions.

Security is a primary requirement because documents may contain confidential information.

## 2. Assets to Protect

- User account credentials
- Authentication sessions
- Uploaded documents
- Document ownership information
- Sharing permissions
- Audit records
- Database credentials
- Supabase service role key

## 3. Potential Security Threats

### Threat 1: Unauthorized Document Access

**Risk:**

A user may attempt to access another user's document by changing a document ID or URL.

**Mitigation:**

- Perform authorization checks on the server.
- Verify document ownership or active sharing permission.
- Never rely only on frontend restrictions.
- Validate access on every document request.

**Testing:**

Automated security tests verify that unauthorized users cannot access documents without appropriate permissions.

**Status:** Automated and manual security tests passed.

---

### Threat 2: Access After Revocation

**Risk:**

A previously authorized user may continue accessing a document after the owner revokes permission.

**Mitigation:**

- Check current permissions on every request.
- Avoid permanent public document URLs.
- Revoke access at the application authorization layer.
- Check authorization for every PDF preview page request.

**Testing:**

After revocation, previously accessible document URLs were tested.

The server returned HTTP 403 Forbidden.

**Status:** Manually verified successfully.

---

### Threat 3: Unauthorized Download

**Risk:**

A view-only user may attempt to download a document.

**Mitigation:**

- Enforce view and download permissions server-side.
- Separate document viewing and downloading endpoints.
- Render PDF pages as images for the in-app preview.
- Restrict the original PDF download endpoint to owners and users with active download permission.

**Testing:**

A user with view-only permission attempted to access the direct download URL.

The server returned HTTP 403 Forbidden.

The PDF was successfully displayed through the protected page-image preview.

**Status:** Manually and automatically verified successfully.

**Limitation:**

Page images can still be captured using screenshots, photography, or other recording methods. TrustVault does not guarantee complete prevention of copying.

---

### Threat 4: Unauthorized Sharing or Revocation

**Risk:**

A non-owner may attempt to share or revoke another user's documents.

**Mitigation:**

- Verify document ownership on sharing requests.
- Verify document ownership on revocation requests.
- Reject unauthorized requests at the server.

**Testing:**

- A non-owner attempted to share another user's document.
- A non-owner attempted to revoke another user's document permission.

Both requests were rejected with HTTP 404 Not Found.

**Status:** Manually and automatically verified successfully.

---

### Threat 5: Unauthorized Document Deletion

**Risk:**

A non-owner may attempt to delete another user's document by manipulating the document ID or sending a direct POST request.

**Mitigation:**

- Verify document ownership on every deletion request.
- Restrict deletion operations to the document owner.
- Reject unauthorized deletion requests at the server.

**Testing:**

A non-owner attempted to delete another user's document through the direct deletion endpoint.

The server returned HTTP 404 Not Found, and the document remained in the database.

**Status:** Manually verified successfully.

---

### Threat 6: Audit Log Tampering

**Risk:**

A user may attempt to modify or delete audit records.

**Mitigation:**

- Restrict audit log modification.
- Use append-only application operations.
- Implement SHA-256 cryptographic hash chaining.
- Store previous hashes and entry hashes.
- Use PostgreSQL triggers to reject audit updates and deletions.
- Provide an audit verification script.

**Testing:**

- SQLAlchemy audit modification attempts were rejected.
- SQLAlchemy audit deletion attempts were rejected.
- Direct PostgreSQL UPDATE operations were rejected by database triggers.
- Direct PostgreSQL DELETE operations were rejected by database triggers.
- Audit chain verification was executed successfully.

**Final verification result:**

`AUDIT CHAIN VALID - 80 records verified.`

**Status:** Application-level and database-level protection verified.

**Security limitation:**

Database triggers and hash chaining provide tamper detection and protection against ordinary application-level modifications. They do not independently protect against a privileged database administrator who can disable triggers or rewrite the entire chain.

## 4. Additional Security Considerations

### Password Security
- Passwords are stored using secure password hashing.
- Plain-text passwords are not stored in the database.

### Session Security
- Flask-Login manages authenticated user sessions.
- Login-required routes restrict access to authenticated users.

### Input and File Validation
- Validate uploaded file extensions and MIME types.
- Enforce file-size restrictions.
- Use server-side validation for permission types.
- Use SQLAlchemy ORM operations for database access.

### CSRF Protection
- Implemented Flask-WTF CSRF protection.
- CSRF tokens are included in application POST forms.
- A POST request without a valid token returned HTTP 400 during manual testing.

### Secret Management
- Environment variables are stored in `.env`.
- `.env` is excluded through `.gitignore`.
- Database credentials and Supabase keys must not be committed to GitHub.

### Storage Security
- Supabase document storage uses a private bucket.
- Public bucket access is disabled.
- Document access is mediated by application authorization checks.

### Production Security
- Configure HTTPS.
- Use secure session cookie settings.
- Configure production environment variables.
- Review deployment access controls.
- Avoid exposing sensitive information in application logs.

## 5. Security Testing Results

### Automated Testing

Command:

```powershell
pytest -v
```

Latest recorded result:

```text
9 passed, 7 warnings
```

The warnings were dependency and API deprecation warnings.

### Audit Integrity Verification

Command:

```powershell
python verify_audit.py
```

Latest recorded result:

```text
AUDIT CHAIN VALID - 80 records verified.
```

### Manual Security Testing

| Security check | Observed result |
|---|---|
| Unauthorized document access | HTTP 403 |
| Access after revocation | HTTP 403 |
| View-only direct download | HTTP 403 |
| Non-owner sharing | HTTP 404 |
| Non-owner revocation | HTTP 404 |
| Non-owner deletion | HTTP 404 |
| Audit modification through SQLAlchemy | Blocked |
| Audit deletion through SQLAlchemy | Blocked |
| PostgreSQL UPDATE trigger | Blocked |
| PostgreSQL DELETE trigger | Blocked |
| PDF page-image preview | Successful |
| Audit hash-chain verification | 80 records verified |

## 6. Future Security Improvements

- Add rate limiting for authentication endpoints.
- Add stronger file-content validation.
- Review session cookie security settings.
- Add dedicated automated tests for PDF preview access and immediate revocation.
- Review access controls for image documents, as browser-displayed images may be saved by users with access.
- Add monitoring for suspicious account activity.
- Consider external or independently protected audit backups.
- Review production HTTPS and deployment configuration.
- Perform periodic security testing.

## 7. Conclusion

TrustVault implements server-side document authorization, permission-based sharing, access revocation, private document storage, and a tamper-evident audit trail.

Automated and manual tests have been performed for the implemented security controls.

The application has passed its recorded automated security tests and the five specified security conditions.

Security testing remains an ongoing process, and production deployment must be separately verified before the application is considered production-ready.