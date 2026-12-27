"""Explicitly reports Mongo availability; never claims fallback writes are persisted."""
from app.config import settings


def mongo_client():
    if not settings.mongo_uri: return None
    try:
        from pymongo import MongoClient
        client = MongoClient(settings.mongo_uri, serverSelectionTimeoutMS=1500)
        client.admin.command("ping")
        db = client[settings.mongo_database]
        db.call_events.create_index("id", unique=True)
        db.escalations.create_index("id", unique=True)
        db.call_events.create_index([("customer_id", 1), ("created_at", -1)])
        db.escalations.create_index([("status", 1), ("priority", -1)])
        return db
    except Exception:
        return None


def persist_document(collection: str, document: dict) -> bool:
    """Write an event only when Mongo responds; False means memory-only fallback."""
    db = mongo_client()
    if db is None: return False
    try:
        payload = dict(document)
        payload.pop("mongo_persisted", None)
        db[collection].replace_one({"id": payload["id"]}, payload, upsert=True)
        return True
    except Exception:
        return False
