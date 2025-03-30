import logging
from pymongo import MongoClient
from django.conf import settings

logging.getLogger("pymongo").setLevel(logging.WARNING)
class MongoDBConnection:
    _client = None

    @classmethod
    def get_client(cls):
        if cls._client is None:
            cls._client = MongoClient(settings.MONGO_DB["URI"])
        return cls._client
    
    
    @classmethod
    def get_db(cls):
        db = cls.get_client()[settings.MONGO_DB["NAME"]]
        return db

    @classmethod
    def get_collection(cls, collection_name):
        db = cls.get_client()[settings.MONGO_DB["NAME"]]
        return db[collection_name]

    @classmethod
    def close(cls):
        if cls._client:
            cls._client.close()
            cls._client = None



