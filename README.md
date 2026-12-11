# TrustVault – Secure Document Sharing System

A secure document management and sharing platform built using Flask, PostgreSQL, and Supabase Storage. TrustVault allows users to upload private documents, share them with specific users, control access permissions, revoke access, and maintain a tamper-evident audit trail.

## 1. Project Overview

TrustVault is designed to provide secure document storage and controlled document sharing.

Users can:

- Register and log in securely.
- Upload and manage private documents.
- Share documents with specific registered users.
- Assign View or Download permissions.
- Revoke previously granted access.
- View documents shared with them.
- Preview and download authorized documents.
- Delete documents they own.
- Review document activity through an audit history.

The application enforces access permissions on the server side to prevent unauthorized document access.

## 2. Problem Statement

Traditional document-sharing systems may expose sensitive files through unauthorized access, uncontrolled sharing, and insufficient activity tracking.

TrustVault addresses these problems through:

- Authentication and authorization.
- Private document storage.
- User-specific sharing permissions.
- Immediate access revocation.
- Server-side permission validation.
- Tamper-evident audit logging.

## 3. Technology Stack

| Component         | Technology                |
| ----------------- | ------------------------- |
| Backend           | Python, Flask             |
| Frontend          | HTML, CSS, JavaScript     |
| Database          | PostgreSQL                |
| Database hosting  | Supabase                  |
| File storage      | Supabase Storage          |
| Authentication    | Flask-Login               |
| Password security | Werkzeug password hashing |
| CSRF protection   | Flask-WTF                 |
| Database ORM      | Flask-SQLAlchemy          |
| Migrations        | Flask-Migrate, Alembic    |
| PDF preview       | PyMuPDF                   |
| Testing           | Pytest                    |
| Version control   | Git and GitHub            |

## 4. Main Features

### User Authentication

- User registration and login.
- Secure password hashing.
- Server-side session management.
- CSRF protection for POST forms.

### Document Management

- Upload PDF, PNG, and JPEG documents.
- Private-by-default document storage.
- Document listing and management.
- Document deletion by the owner.

### Document Sharing

- Share documents with registered users.
- Assign View or Download permissions.
- Update existing permissions.
- Revoke access when required.

### Access Control

- Document owners have access to their documents.
- Shared users can access only documents granted to them.
- View-only users cannot download the original file.
- Every document access request is checked server-side.
- Revoked users cannot reuse old document URLs.

### Audit Logging

- Records document uploads, views, downloads, shares, revocations, deletions, and account activities where implemented.
- Stores actor, document reference, action, timestamp, and audit hashes.
- Maintains a cryptographic hash chain.
- PostgreSQL triggers prevent direct UPDATE and DELETE operations on audit records.
- Audit history displays timestamps in Indian Standard Time (IST).

## 5. Security Requirements

TrustVault implements the following security conditions:

| ID | Security requirement                                                                        |
| -- | ------------------------------------------------------------------------------------------- |
| G1 | Prevent unauthorized document access.                                                       |
| G2 | Immediately revoke access when permissions are revoked.                                     |
| G3 | Prevent View-only users from downloading documents.                                         |
| G4 | Restrict sharing, revocation, and deletion to document owners or authorized administrators. |
| G5 | Maintain immutable, tamper-evident audit records.                                           |

## 6. Project Structure

```text
TrustVault/
│
├── app/
│   ├── __init__.py
│   ├── extensions.py
│   │
│   ├── models/
│   │   ├── __init__.py
│   │   ├── user.py
│   │   ├── document.py
│   │   ├── permission.py
│   │   └── audit.py
│   │
│   ├── routes/
│   │   ├── __init__.py
│   │   ├── auth.py
│   │   └── documents.py
│   │
│   ├── services/
│   │   └── storage.py
│   │
│   ├── templates/
│   └── static/
│
├── migrations/
│   ├── versions/
│   ├── env.py
│   └── alembic.ini
│
├── tests/
│   └── test_security.py
│
├── .env
├── .gitignore
├── requirements.txt
├── run.py
├── verify_audit.py
├── PROMPTS.md
├── THREATS.md
└── README.md
```

## 7. Installation and Setup

### Prerequisites

- Python 3.13 or compatible Python version.
- Git.
- Supabase account.
- PostgreSQL database.
- Visual Studio Code or another code editor.

### Step 1: Clone the repository

```bash
git clone https://github.com/andradivya2402/TrustVault.git
cd TrustVault
```

### Step 2: Create a virtual environment

Windows PowerShell:

```powershell
python -m venv .venv
```

Activate it:

```powershell
.\.venv\Scripts\Activate.ps1
```

### Step 3: Install dependencies

```powershell
pip install -r requirements.txt
```

### Step 4: Configure environment variables

Create a `.env` file in the project root.

Add the following configuration using your own Supabase credentials:

```env
SECRET_KEY=your_flask_secret_key

DATABASE_URL=your_postgresql_connection_string

SUPABASE_URL=your_supabase_project_url

SUPABASE_KEY=your_supabase_secret_key
```

**Important:** Never commit `.env` or expose database passwords and Supabase secret keys in GitHub.

### Step 5: Configure Supabase Storage

1. Open your Supabase project.
2. Navigate to Storage.
3. Create a bucket named `trustvault-documents`.
4. Keep the bucket private.
5. Configure the allowed file types and file-size restrictions.

### Step 6: Apply database migrations

```powershell
flask --app run db upgrade
```

### Step 7: Start the application

```powershell
python run.py
```

Open the application:

[http://127.0.0.1:5000/login](http://127.0.0.1:5000/login)

## 8. Running Tests

Run the automated security tests:

```powershell
pytest -v
```

The project has previously passed nine automated security tests.

## 9. Audit Verification

To verify the cryptographic audit chain:

```powershell
python verify_audit.py
```

A successful verification should display a message similar to:

```text
AUDIT CHAIN VALID - 80 records verified.
```

The number of records may change as new application activities are recorded.

PostgreSQL audit triggers additionally prevent direct modification and deletion of audit records.

## 10. Security Testing

The following security scenarios have been tested:

| Test                             | Expected behavior    |
| -------------------------------- | -------------------- |
| Unauthorized document access     | Request is rejected  |
| Access after revocation          | Request is rejected  |
| View-only user attempts download | Request is rejected  |
| Non-owner attempts sharing       | Request is rejected  |
| Non-owner attempts revocation    | Request is rejected  |
| Non-owner attempts deletion      | Request is rejected  |
| Audit modification               | Rejected             |
| Audit deletion                   | Rejected             |
| Audit chain verification         | Hash chain validates |

## 11. Documentation

Additional project documentation:

- `PROMPTS.md` – AI-assisted development prompts, generated outputs, developer corrections, and related commits.
- `THREATS.md` – Security threats, vulnerabilities, and mitigation strategies.

## 12. Future Enhancements

- Multi-factor authentication.
- Advanced role-based access control.
- Document expiration and automatic access revocation.
- Email notifications for sharing and access changes.
- Improved audit monitoring and alerting.
- Automated security and integration testing.

## 13. Author

**Divya Andra**

GitHub: [https://github.com/andradivya2402](https://github.com/andradivya2402)

Project: TrustVault – Secure Document Sharing System

---

*TrustVault focuses on secure document management, controlled sharing, authorization, and tamper-evident auditing.*
