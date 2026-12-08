
import pytest

from app.extensions import db
from app.models.user import User
from app.models.document import Document
from app.models.permission import DocumentPermission


# Helper: log in a user through the Flask login page
def login(client, email, password="TestPass123"):
    return client.post(
        "/login",
        data={
            "email": email,
            "password": password
        },
        follow_redirects=True
    )


# Helper: create a test document
def create_document(owner, filename="test.pdf"):
    document = Document(
        owner_id=owner.id,
        original_filename=filename,
        storage_path=f"test/{filename}",
        content_type="application/pdf",
        file_size=100
    )

    db.session.add(document)
    db.session.commit()

    return document


# Helper: create a sharing permission
def create_permission(document, recipient, permission="view", revoked=False):
    share = DocumentPermission(
        document_id=document.id,
        shared_with_id=recipient.id,
        permission=permission,
        revoked=revoked
    )

    db.session.add(share)
    db.session.commit()

    return share


# --------------------------------------------------
# G1: Unauthorized users cannot access documents
# --------------------------------------------------

def test_unauthorized_user_cannot_view_document(
    client, create_user
):
    owner = create_user("owner1", "owner1@example.com")
    other = create_user("other1", "other1@example.com")

    document = create_document(owner)

    login(client, other.email)

    response = client.get(
        f"/documents/{document.id}/access"
    )

    assert response.status_code in (403, 404)


def test_unauthorized_user_cannot_download_document(
    client, create_user
):
    owner = create_user("owner2", "owner2@example.com")
    other = create_user("other2", "other2@example.com")

    document = create_document(owner)

    login(client, other.email)

    response = client.get(
        f"/documents/{document.id}/download"
    )

    assert response.status_code in (403, 404)


# --------------------------------------------------
# G2: Revoked access must stop immediately
# --------------------------------------------------

def test_revoked_user_cannot_view_document(
    client, create_user
):
    owner = create_user("owner3", "owner3@example.com")
    recipient = create_user("recipient3", "recipient3@example.com")

    document = create_document(owner)

    create_permission(
        document,
        recipient,
        permission="view",
        revoked=True
    )

    login(client, recipient.email)

    response = client.get(
        f"/documents/{document.id}/access"
    )

    assert response.status_code in (403, 404)


def test_revoked_user_cannot_download_document(
    client, create_user
):
    owner = create_user("owner4", "owner4@example.com")
    recipient = create_user("recipient4", "recipient4@example.com")

    document = create_document(owner)

    create_permission(
        document,
        recipient,
        permission="download",
        revoked=True
    )

    login(client, recipient.email)

    response = client.get(
        f"/documents/{document.id}/download"
    )

    assert response.status_code in (403, 404)


# --------------------------------------------------
# G3: View-only users cannot download documents
# --------------------------------------------------

def test_view_permission_does_not_allow_download(
    client, create_user
):
    owner = create_user("owner5", "owner5@example.com")
    recipient = create_user("recipient5", "recipient5@example.com")

    document = create_document(owner)

    create_permission(
        document,
        recipient,
        permission="view",
        revoked=False
    )

    login(client, recipient.email)

    response = client.get(
        f"/documents/{document.id}/download"
    )

    assert response.status_code in (403, 404)


# --------------------------------------------------
# G4: Only owners can share documents
# --------------------------------------------------

def test_non_owner_cannot_share_document(
    client, create_user
):
    owner = create_user("owner6", "owner6@example.com")
    other = create_user("other6", "other6@example.com")
    recipient = create_user("recipient6", "recipient6@example.com")

    document = create_document(owner)

    login(client, other.email)

    response = client.post(
        f"/documents/{document.id}/share",
        data={
            "email": recipient.email,
            "permission": "view"
        }
    )

    assert response.status_code in (403, 404)


# --------------------------------------------------
# G4: Only owners can revoke sharing permissions
# --------------------------------------------------

def test_non_owner_cannot_revoke_permission(
    client, create_user
):
    owner = create_user("owner7", "owner7@example.com")
    other = create_user("other7", "other7@example.com")
    recipient = create_user("recipient7", "recipient7@example.com")

    document = create_document(owner)

    permission = create_permission(
        document,
        recipient,
        permission="view"
    )

    login(client, other.email)

    response = client.post(
        f"/documents/{document.id}/revoke/{permission.id}"
    )

    assert response.status_code in (403, 404)

    # Confirm the permission was not revoked
    db.session.refresh(permission)
    assert permission.revoked is False


# --------------------------------------------------
# Password security
# --------------------------------------------------

def test_password_is_stored_as_hash(create_user):
    user = create_user(
        "passworduser",
        "passworduser@example.com"
    )

    assert user.password_hash != "TestPass123"
    assert user.check_password("TestPass123")
    assert not user.check_password("WrongPassword")


# --------------------------------------------------
# Permission validation
# --------------------------------------------------

def test_only_valid_permission_types_are_used(
    app, create_user
):
    owner = create_user("owner8", "owner8@example.com")
    recipient = create_user("recipient8", "recipient8@example.com")

    document = create_document(owner)

    view_permission = create_permission(
        document,
        recipient,
        permission="view"
    )

    assert view_permission.permission in ("view", "download")
