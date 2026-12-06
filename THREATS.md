
# THREATS.md

# TrustVault - Security Threat Model

## 1. Introduction

TrustVault is a secure document-sharing application.
It allows users to upload private documents and share
them with specific users through controlled permissions.

Security is a primary requirement because documents
may contain confidential information.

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
A user may attempt to access another user's document
by changing a document ID or URL.

**Mitigation:**
- Perform authorization checks on the server.
- Verify document ownership or active sharing permission.
- Never rely only on frontend restrictions.

**Required test:**
Attempt to access another user's document using its ID.

### Threat 2: Access After Revocation

**Risk:**
A previously authorized user may continue accessing
a document after the owner revokes permission.

**Mitigation:**
- Check current permissions on every request.
- Avoid permanent public document URLs.
- Revoke access at the application authorization layer.

**Required test:**
Revoke sharing and attempt access using the old link.

### Threat 3: Unauthorized Download

**Risk:**
A view-only user may attempt to download a document.

**Mitigation:**
- Enforce view and download permissions server-side.
- Separate document viewing and downloading endpoints.

**Required test:**
Attempt to download a document with view-only permission.

### Threat 4: Unauthorized Sharing or Revocation

**Risk:**
A non-owner may attempt to share or revoke another
user's documents.

**Mitigation:**
- Verify ownership on every sharing and revocation request.
- Reject unauthorized API requests.

**Required test:**
Attempt sharing and revocation using a non-owner account.

### Threat 5: Audit Log Tampering

**Risk:**
A user may attempt to modify or delete audit records.

**Mitigation:**
- Restrict audit log modification.
- Use append-only application operations.
- Implement cryptographic hash chaining.
- Verify audit record integrity.

**Required test:**
Attempt to modify an audit record and verify
the integrity of the audit chain.

## 4. Additional Security Considerations

- Password hashing
- Session security
- Input validation
- Secure file upload validation
- File size restrictions
- CSRF protection
- SQL injection prevention
- Secret management
- Secure deployment configuration

## 5. Security Testing Status

Security tests will be added and executed as
the corresponding features are implemented.

No security guarantee should be considered passed
until its test has been executed successfully.
