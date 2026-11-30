"""MongoDB access. Falls back to in-memory storage if MongoDB is not running,
so the demo still works during evaluation."""
import os, datetime
from dotenv import load_dotenv
from pymongo import MongoClient
from bson import ObjectId

load_dotenv()
_memory = []
_col = None
try:
    _client = MongoClient(os.getenv('MONGO_URI', 'mongodb://localhost:27017'),
                          serverSelectionTimeoutMS=2000)
    _client.admin.command('ping')
    _col = _client[os.getenv('DB_NAME', 'ai_fullstack')]['predictions']
    print('Connected to MongoDB')
except Exception as e:
    print('MongoDB unavailable, using in-memory storage:', e)

USING_MONGO = _col is not None

def add_prediction(doc):
    doc['created_at'] = datetime.datetime.utcnow().isoformat()
    if _col is not None:
        res = _col.insert_one(dict(doc))
        doc['id'] = str(res.inserted_id)
    else:
        doc['id'] = str(len(_memory) + 1)
        _memory.append(dict(doc))
    return doc

def list_predictions(limit=100):
    if _col is not None:
        items = []
        for d in _col.find().sort('_id', -1).limit(limit):
            d['id'] = str(d.pop('_id'))
            items.append(d)
        return items
    return list(reversed(_memory))[:limit]

def delete_prediction(pid):
    global _memory
    if _col is not None:
        return _col.delete_one({'_id': ObjectId(pid)}).deleted_count > 0
    n = len(_memory)
    _memory = [d for d in _memory if d['id'] != pid]
    return len(_memory) < n
