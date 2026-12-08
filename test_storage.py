
from dotenv import load_dotenv
import os
from supabase import create_client

load_dotenv()

url = os.getenv("SUPABASE_URL")
key = os.getenv("SUPABASE_KEY")

if not url or not key:
    raise RuntimeError("Supabase credentials are missing from .env")

try:
    client = create_client(url, key)

    buckets = client.storage.list_buckets()

    print("Supabase connection successful!")
    print("Available buckets:")

    for bucket in buckets:
        print("-", bucket.name)

    if any(bucket.name == "trustvault-documents" for bucket in buckets):
        print("TrustVault private bucket found!")

except Exception as error:
    print("Supabase connection failed:", error)
