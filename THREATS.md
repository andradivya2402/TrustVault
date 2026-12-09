

\# TrustVault - Security Threat Model



\## 1. Introduction



TrustVault is a secure document-sharing application built

using Flask, PostgreSQL, Supabase Storage, HTML, CSS and JavaScript.



It allows users to upload private documents and share them

with specific users through controlled permissions.



Security is a primary requirement because documents may

contain confidential information.



\## 2. Assets to Protect



\- User account credentials

\- Authentication sessions

\- Uploaded documents

\- Document ownership information

\- Sharing permissions

\- Audit records

\- Database credentials

\- Supabase service role key



\## 3. Potential Security Threats



\### Threat 1: Unauthorized Document Access



\*\*Risk:\*\*



A user may attempt to access another user's document

by changing a document ID or URL.



\*\*Mitigation:\*\*



\- Perform authorization checks on the server.

\- Verify document ownership or active sharing permission.

\- Never rely only on frontend restrictions.



\*\*Testing:\*\*



Automated tests verify that unauthorized users cannot

view or download another user's documents.



\*\*Status:\*\* Tested successfully.



\### Threat 2: Access After Revocation



\*\*Risk:\*\*



A previously authorized user may continue accessing

a document after the owner revokes permission.



\*\*Mitigation:\*\*



\- Check current permissions on every request.

\- Avoid permanent public document URLs.

\- Revoke access at the application authorization layer.

\- Check authorization for every PDF preview page request.



\*\*Testing:\*\*



After revocation, previously accessible document and

PDF preview URLs were tested.



Both requests returned HTTP 403 Forbidden.



\*\*Status:\*\* Manually verified successfully.



\### Threat 3: Unauthorized Download



\*\*Risk:\*\*



A view-only user may attempt to download a document.



\*\*Mitigation:\*\*



\- Enforce view and download permissions server-side.

\- Separate document viewing and downloading endpoints.

\- Render PDF pages as images for the in-app preview.

\- Restrict the original PDF download endpoint to owners

&#x20; and users with active download permission.



\*\*Testing:\*\*



A user with view-only permission attempted to access

the direct download URL.



The server returned HTTP 403 Forbidden.



The PDF was successfully displayed through the

protected page-image preview.



\*\*Status:\*\* Manually verified successfully.



\*\*Limitation:\*\*



Page images can still be captured using screenshots,

photography or other recording methods. TrustVault

does not guarantee complete prevention of copying.



\### Threat 4: Unauthorized Sharing or Revocation



\*\*Risk:\*\*



A non-owner may attempt to share or revoke another

user's documents.



\*\*Mitigation:\*\*



\- Verify document ownership on sharing requests.

\- Verify document ownership on revocation requests.

\- Reject unauthorized requests at the server.



\*\*Testing:\*\*



Automated security tests cover non-owner sharing

and revocation attempts.



\*\*Status:\*\* Automated tests passed.



\### Threat 5: Audit Log Tampering



\*\*Risk:\*\*



A user may attempt to modify or delete audit records.



\*\*Mitigation:\*\*



\- Restrict audit log modification.

\- Use append-only application operations.

\- Implement SHA-256 cryptographic hash chaining.

\- Store previous hashes and entry hashes.

\- Use PostgreSQL triggers to reject audit updates

&#x20; and deletions.

\- Provide an audit verification script.



\*\*Testing:\*\*



\- Database update and delete protection was tested.

\- Audit chain verification was executed.

\- The verification script reported 33 valid records.



\*\*Status:\*\* Verified successfully.



\## 4. Additional Security Considerations



\- Password hashing

\- Server-side session management

\- Input validation

\- File extension and MIME-type validation

\- File size restrictions

\- CSRF protection

\- SQL injection prevention

\- Secret management

\- Secure deployment configuration

\- HTTPS in production



Items listed here must be reviewed and tested

before production deployment.



\## 5. Security Testing Results



\### Automated Testing



Command:



&#x20;   pytest -q



Result:



&#x20;   9 passed, 7 warnings



The warnings were dependency and API deprecation warnings.



\### Audit Integrity Verification



Command:



&#x20;   python verify\_audit.py



Result:



&#x20;   AUDIT CHAIN VALID - 33 records verified.



\### Manual Security Testing



| Security check | Observed result |

|---|---|

| View-only direct download | HTTP 403 |

| Revoked document access | HTTP 403 |

| Revoked PDF preview access | HTTP 403 |

| PDF page-image preview | Successful |

| Audit update/delete protection | Tested |



\## 6. Security Limitations and Future Improvements



\- Implement and verify CSRF protection on state-changing forms.

\- Review session cookie security settings.

\- Add stronger file-content validation.

\- Add rate limiting for authentication endpoints.

\- Configure HTTPS and production security settings.

\- Consider stronger audit-chain protection against

&#x20; privileged database administrators.

\- Prevent exposure of sensitive information in logs.

\- Add dedicated automated tests for PDF preview access

&#x20; and immediate revocation.



\## 7. Conclusion



TrustVault implements server-side document authorization,

permission-based sharing, access revocation and a

tamper-evident audit trail.



Automated and manual tests have been performed for

the implemented security controls.



Security testing remains an ongoing process, and

the application must undergo deployment testing

before production use.



