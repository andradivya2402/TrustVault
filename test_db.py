
from app import create_app
from app.models.document import Document
from app.models.audit import AuditLog

app = create_app()

with app.app_context():
    documents = Document.query.all()

    print("Total documents:", len(documents))

    for doc in documents:
        print("Document ID:", doc.id)
        print("Filename:", doc.original_filename)
        print("Owner ID:", doc.owner_id)
        print("File size:", doc.file_size)
        print("Storage path exists:", bool(doc.storage_path))

    print("Total audit records:", AuditLog.query.count())
