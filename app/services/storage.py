
import os
from supabase import create_client

BUCKET_NAME = "trustvault-documents"


def get_storage_client():
    url = os.getenv("SUPABASE_URL")
    key = os.getenv("SUPABASE_KEY")

    if not url or not key:
        raise RuntimeError("Supabase credentials missing from .env")

    return create_client(url, key)


def upload_file(storage_path, file_data, content_type):
    client = get_storage_client()

    return client.storage.from_(BUCKET_NAME).upload(
        path=storage_path,
        file=file_data,
        file_options={
            "content-type": content_type,
            "upsert": "false"
        }
    )


def download_file(storage_path):
    client = get_storage_client()

    return client.storage.from_(BUCKET_NAME).download(storage_path)


def delete_file(storage_path):
    client = get_storage_client()

    return client.storage.from_(BUCKET_NAME).remove([storage_path])
