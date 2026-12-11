
import uuid
from io import BytesIO
from datetime import datetime, timezone
from zoneinfo import ZoneInfo
import pymupdf

from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    flash,
    send_file,
    abort,
    make_response
)

from flask_login import login_required, current_user
from werkzeug.utils import secure_filename
from sqlalchemy import or_

from app.extensions import db
from app.models.document import Document
from app.models.audit import AuditLog
from app.models.permission import DocumentPermission
from app.models.user import User

from app.services.storage import (
    upload_file,
    download_file,
    delete_file
)


documents = Blueprint("documents", __name__)

ALLOWED_EXTENSIONS = {"pdf", "png", "jpg", "jpeg"}
MAX_FILE_SIZE = 10 * 1024 * 1024


# -------------------------------------------------
# ALLOWED FILE CHECK
# -------------------------------------------------

def allowed_file(filename):
    return (
        "." in filename
        and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS
    )


# -------------------------------------------------
# MY DOCUMENTS
# -------------------------------------------------

@documents.route("/documents")
@login_required
def my_documents():

    owned = Document.query.filter_by(
        owner_id=current_user.id
    ).order_by(Document.created_at.desc()).all()

    return render_template(
        "documents.html",
        documents=owned
    )


# -------------------------------------------------
# UPLOAD DOCUMENT
# -------------------------------------------------

@documents.route("/documents/upload", methods=["GET", "POST"])
@login_required
def upload_document():

    if request.method == "POST":

        uploaded_file = request.files.get("document")

        if not uploaded_file or not uploaded_file.filename:
            flash("Please select a file.", "error")
            return redirect(url_for("documents.upload_document"))

        filename = secure_filename(uploaded_file.filename)

        if not filename or not allowed_file(filename):
            flash("Only PDF, PNG and JPG files are allowed.", "error")
            return redirect(url_for("documents.upload_document"))

        file_data = uploaded_file.read()

        if not file_data or len(file_data) > MAX_FILE_SIZE:
            flash("File is empty or exceeds 10 MB.", "error")
            return redirect(url_for("documents.upload_document"))

        expected_types = {
            "pdf": "application/pdf",
            "png": "image/png",
            "jpg": "image/jpeg",
            "jpeg": "image/jpeg"
        }

        extension = filename.rsplit(".", 1)[1].lower()
        content_type = uploaded_file.mimetype

        if content_type != expected_types[extension]:
            flash("File type does not match its extension.", "error")
            return redirect(url_for("documents.upload_document"))

        storage_path = (
            f"{current_user.id}/{uuid.uuid4().hex}_{filename}"
        )

        uploaded_to_storage = False

        try:
            upload_file(storage_path, file_data, content_type)
            uploaded_to_storage = True

            document = Document(
                owner_id=current_user.id,
                original_filename=filename,
                storage_path=storage_path,
                content_type=content_type,
                file_size=len(file_data)
            )

            db.session.add(document)
            db.session.flush()

            audit = AuditLog(
                actor_id=current_user.id,
                document_id=document.id,
                action="UPLOAD",
                details=f"Uploaded {filename}"
            )

            db.session.add(audit)
            db.session.commit()

            flash("Document uploaded successfully!", "success")

            return redirect(url_for("documents.my_documents"))

        except Exception as error:
            db.session.rollback()

            if uploaded_to_storage:
                try:
                    delete_file(storage_path)
                except Exception as cleanup_error:
                    print("STORAGE CLEANUP ERROR:", cleanup_error)

            print("UPLOAD ERROR:", error)

            flash("Document upload failed.", "error")

    return render_template("upload.html")


# -------------------------------------------------
# SHARE DOCUMENT
# -------------------------------------------------

@documents.route(
    "/documents/<int:document_id>/share",
    methods=["POST"]
)
@login_required
def share_document(document_id):

    document = Document.query.filter_by(
        id=document_id,
        owner_id=current_user.id
    ).first_or_404()

    email = request.form.get("email", "").strip().lower()
    permission_type = request.form.get("permission", "")

    if not email:
        flash("Recipient email is required.", "error")
        return redirect(url_for("documents.my_documents"))

    if permission_type not in ("view", "download"):
        abort(400)

    recipient = User.query.filter_by(email=email).first()

    if not recipient:
        flash("Recipient account not found.", "error")
        return redirect(url_for("documents.my_documents"))

    if recipient.id == current_user.id:
        flash("You cannot share a document with yourself.", "error")
        return redirect(url_for("documents.my_documents"))

    existing = DocumentPermission.query.filter_by(
        document_id=document.id,
        shared_with_id=recipient.id,
        revoked=False
    ).first()

    if existing:
        existing.permission = permission_type

    else:
        permission = DocumentPermission(
            document_id=document.id,
            shared_with_id=recipient.id,
            permission=permission_type,
            revoked=False
        )

        db.session.add(permission)

    db.session.add(AuditLog(
        actor_id=current_user.id,
        document_id=document.id,
        action="SHARE",
        details=f"Shared with {email}: {permission_type}"
    ))

    db.session.commit()

    flash("Document shared successfully.", "success")

    return redirect(url_for("documents.my_documents"))


# -------------------------------------------------
# VIEW SHARED DOCUMENTS
# -------------------------------------------------

@documents.route("/shared")
@login_required
def shared_documents():

    permissions = DocumentPermission.query.filter_by(
        shared_with_id=current_user.id,
        revoked=False
    ).all()

    return render_template(
        "shared_documents.html",
        permissions=permissions
    )


# -------------------------------------------------
# VIEW DOCUMENT
# -------------------------------------------------

@documents.route("/documents/<int:document_id>/access")
@login_required
def access_document(document_id):

    document = Document.query.get_or_404(document_id)

    is_owner = document.owner_id == current_user.id

    if not is_owner:
        permission = DocumentPermission.query.filter_by(
            document_id=document.id,
            shared_with_id=current_user.id,
            revoked=False
        ).first()

        if not permission:
            abort(403)

    try:
        file_data = download_file(document.storage_path)

        # PDF files use the page-image viewer.
        if document.content_type == "application/pdf":

            pdf = pymupdf.open(
                stream=file_data,
                filetype="pdf"
            )

            page_count = pdf.page_count
            pdf.close()

            db.session.add(AuditLog(
                actor_id=current_user.id,
                document_id=document.id,
                action="VIEW",
                details="Opened PDF preview"
            ))

            db.session.commit()

            response = render_template(
                "preview.html",
                document=document,
                page_count=page_count
            )

            result = make_response(response)
            result.headers["Cache-Control"] = "no-store, private"

            return result

        # Non-PDF image files are displayed inline.
        db.session.add(AuditLog(
            actor_id=current_user.id,
            document_id=document.id,
            action="VIEW",
            details="Viewed image document"
        ))

        db.session.commit()

        result = send_file(
            BytesIO(file_data),
            mimetype=document.content_type,
            as_attachment=False
        )

        result.headers["Cache-Control"] = "no-store, private"

        return result

    except Exception as error:
        db.session.rollback()
        print("DOCUMENT VIEW ERROR:", error)
        abort(500)


# -------------------------------------------------
# PROTECTED PDF PAGE PREVIEW
# -------------------------------------------------

@documents.route(
    "/documents/<int:document_id>/preview/<int:page_number>"
)
@login_required
def preview_page(document_id, page_number):

    document = Document.query.get_or_404(document_id)

    # Check ownership or active sharing permission
    # on every individual page request.
    is_owner = document.owner_id == current_user.id

    if not is_owner:
        permission = DocumentPermission.query.filter_by(
            document_id=document.id,
            shared_with_id=current_user.id,
            revoked=False
        ).first()

        if not permission:
            abort(403)

    if document.content_type != "application/pdf":
        abort(404)

    try:
        file_data = download_file(document.storage_path)

        pdf = pymupdf.open(
            stream=file_data,
            filetype="pdf"
        )

        if page_number < 0 or page_number >= pdf.page_count:
            pdf.close()
            abort(404)

        page = pdf.load_page(page_number)

        # Render PDF page as a PNG image.
        pixmap = page.get_pixmap(
            matrix=pymupdf.Matrix(1.5, 1.5),
            alpha=False
        )

        image_data = pixmap.tobytes("png")
        pdf.close()

        response = send_file(
            BytesIO(image_data),
            mimetype="image/png",
            as_attachment=False
        )

        response.headers["Cache-Control"] = "no-store, private"
        response.headers["X-Content-Type-Options"] = "nosniff"

        return response

    except Exception as error:
        db.session.rollback()
        print("PDF PREVIEW ERROR:", error)
        abort(500)


# -------------------------------------------------
# DOWNLOAD DOCUMENT
# -------------------------------------------------

@documents.route("/documents/<int:document_id>/download")
@login_required
def download_document(document_id):

    document = Document.query.get_or_404(document_id)

    is_owner = document.owner_id == current_user.id

    if not is_owner:

        permission = DocumentPermission.query.filter_by(
            document_id=document.id,
            shared_with_id=current_user.id,
            revoked=False,
            permission="download"
        ).first()

        if not permission:
            abort(403)

    try:
        file_data = download_file(document.storage_path)

        db.session.add(AuditLog(
            actor_id=current_user.id,
            document_id=document.id,
            action="DOWNLOAD",
            details="Document downloaded"
        ))

        db.session.commit()

        return send_file(
            BytesIO(file_data),
            mimetype=document.content_type,
            as_attachment=True,
            download_name=document.original_filename
        )

    except Exception as error:
        db.session.rollback()
        print("DOCUMENT DOWNLOAD ERROR:", error)
        abort(500)


# -------------------------------------------------
# AUDIT HISTORY
# -------------------------------------------------

@documents.route("/audit")
@login_required
def audit_history():

    # Get IDs of documents owned by the current user.
    owned_document_ids = db.session.query(
        Document.id
    ).filter_by(
        owner_id=current_user.id
    )

    # Fetch audit records for owned documents and the user's
    # own login, logout, and delete activities.
    logs = AuditLog.query.filter(
        or_(
            AuditLog.document_id.in_(owned_document_ids),

            (
                (AuditLog.actor_id == current_user.id)
                & (
                    AuditLog.action.in_([
                        "LOGIN",
                        "LOGOUT",
                        "DELETE"
                    ])
                )
            )
        )
    ).order_by(
        AuditLog.created_at.desc()
    ).all()

    # Convert UTC timestamps to Indian Standard Time.
    ist = ZoneInfo("Asia/Kolkata")

    for log in logs:

        if log.created_at:

            timestamp = log.created_at

            # If timestamp has no timezone, treat it as UTC.
            if timestamp.tzinfo is None:
                timestamp = timestamp.replace(
                    tzinfo=timezone.utc
                )

            # Convert timestamp to IST for display.
            log.display_created_at = timestamp.astimezone(ist)

        else:
            log.display_created_at = None

    return render_template(
        "audit.html",
        logs=logs
    )


# -------------------------------------------------
# REVOKE ACCESS
# -------------------------------------------------

@documents.route(
    "/documents/<int:document_id>/revoke/<int:permission_id>",
    methods=["POST"]
)
@login_required
def revoke_access(document_id, permission_id):

    document = Document.query.filter_by(
        id=document_id,
        owner_id=current_user.id
    ).first_or_404()

    permission = DocumentPermission.query.filter_by(
        id=permission_id,
        document_id=document.id,
        revoked=False
    ).first_or_404()

    permission.revoked = True
    permission.revoked_at = datetime.now(timezone.utc)

    db.session.add(AuditLog(
        actor_id=current_user.id,
        document_id=document.id,
        action="REVOKE",
        details=f"Revoked access for user {permission.shared_with_id}"
    ))

    db.session.commit()

    flash("Access revoked successfully.", "success")

    return redirect(url_for("documents.my_documents"))

# -------------------------------------------------
# DELETE DOCUMENT — OWNER ONLY
# -------------------------------------------------

@documents.route(
    "/documents/<int:document_id>/delete",
    methods=["POST"]
)
@login_required
def delete_document(document_id):

    document = Document.query.filter_by(
        id=document_id,
        owner_id=current_user.id
    ).first_or_404()

    # Preserve details before deleting the document.
    filename = document.original_filename
    storage_path = document.storage_path
    original_document_id = document.id

    try:
        # Remove the private file first.
        delete_file(storage_path)

        # Preserve historical audit records.
        # The database FK sets their document_id to NULL.
        audit = AuditLog(
            actor_id=current_user.id,
            document_id=original_document_id,
            action="DELETE",
            details=(
                f"Deleted document ID {original_document_id}: "
                f"{filename}"
            )
        )

        db.session.add(audit)

        # Delete the document and associated permissions.
        db.session.delete(document)

        db.session.commit()

        flash("Document deleted successfully.", "success")

    except Exception as error:
        db.session.rollback()

        print("DOCUMENT DELETE ERROR:", error)

        flash(
            "Document deletion failed. Please try again.",
            "error"
        )

    return redirect(url_for("documents.my_documents"))
