import logging
from pymongo import MongoClient
from pymongo.server_api import ServerApi
from django.conf import settings

logging.getLogger("pymongo").setLevel(logging.WARNING)

class MongoDBConnection:
    _client = None

    @classmethod
    def get_client(cls, encrypt = False):
        if cls._client is None:
            cls._client = MongoClient(
                settings.MONGO_URI,
                server_api=ServerApi('1'))
        return cls._client

    @classmethod
    def get_db(cls):
        db = cls.get_client()[f"{settings.MONGO_DB_NAME}"]
        return db

    @classmethod
    def get_collection(cls, collection_name):
        db = cls.get_db()
        return db[collection_name]

    @classmethod
    def close(cls):
        if cls._client:
            cls._client.close()
            cls._client = None
