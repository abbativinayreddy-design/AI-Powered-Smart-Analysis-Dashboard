"""MongoDB storage with an in-memory fallback for local demonstrations."""
import datetime
import os

from bson import ObjectId
from bson.errors import InvalidId
from dotenv import load_dotenv
from pymongo import MongoClient

load_dotenv()
_memory = []
_col = None
_client = None

try:
    _client = MongoClient(
        os.getenv("MONGO_URI", "mongodb://localhost:27017"),
        serverSelectionTimeoutMS=2000,
    )
    _client.admin.command("ping")
    _col = _client[os.getenv("DB_NAME", "ai_fullstack")]["predictions"]
    print("Connected to MongoDB")
except Exception as exc:
    print("MongoDB unavailable; using in-memory storage:", exc)
    if _client is not None:
        _client.close()
    _client = None

USING_MONGO = _col is not None


def add_prediction(doc):
    record = dict(doc)
    record["created_at"] = datetime.datetime.now(datetime.timezone.utc).isoformat()
    if _col is not None:
        result = _col.insert_one(record)
        record["id"] = str(result.inserted_id)
    else:
        record["id"] = str(len(_memory) + 1)
        _memory.append(record)
    return record


def list_predictions(limit=100):
    if _col is not None:
        records = []
        for record in _col.find().sort("_id", -1).limit(limit):
            record["id"] = str(record.pop("_id"))
            records.append(record)
        return records
    return list(reversed(_memory))[:limit]


def delete_prediction(pid):
    global _memory
    if _col is not None:
        try:
            object_id = ObjectId(pid)
        except (InvalidId, TypeError):
            return False
        return _col.delete_one({"_id": object_id}).deleted_count > 0

    old_count = len(_memory)
    _memory = [record for record in _memory if record["id"] != pid]
    return len(_memory) < old_count
