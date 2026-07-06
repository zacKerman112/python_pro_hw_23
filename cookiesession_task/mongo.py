from typing import Any

from django.conf import settings
from pymongo import MongoClient
from pymongo.collection import Collection


def get_books_collection() -> Collection[dict[str, Any]]:
    client = MongoClient(settings.MONGO_URI, serverSelectionTimeoutMS=2000)
    database = client[settings.MONGO_DB_NAME]
    return database['books']
