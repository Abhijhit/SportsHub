import os
from pymongo import MongoClient
from dotenv import load_dotenv

load_dotenv()
_client = None
_db = None

def get_db():
    global _client, _db
    if _db is None:
        uri = os.getenv("MONGO_URI", "mongodb://127.0.0.1:27017/")
        _client = MongoClient(uri, serverSelectionTimeoutMS=4000)
        _client.admin.command("ping")
        _db = _client[os.getenv("MONGO_DB", "sportshub")]
        _db.users.create_index("email", unique=True)
        _db.teams.create_index("name", unique=True)
        _db.players.create_index([("name", 1), ("team_id", 1)])
    return _db
