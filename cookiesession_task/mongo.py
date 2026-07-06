from django.conf import settings
from pymongo import MongoClient


def get_books_collection():
    client = MongoClient(settings.MONGO_URI, serverSelectionTimeoutMS=2000)
    database = client[settings.MONGO_DB_NAME]
    return database['books']
