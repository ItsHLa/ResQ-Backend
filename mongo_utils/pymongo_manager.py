from pymongo import ReturnDocument
from mongo_utils.csfle_helper import CSFLEHelper
from mongo_utils.pymongo_connection import MongoDBConnection

class PyMongoManager:

    def __init__(self, 
                collection_name,
                enable_encryption = False,
                *args, **kwargs):
        self.encryption = enable_encryption
        self.collection = MongoDBConnection.get_collection(collection_name)
        if self.encryption:
            self.encrypt_helper = CSFLEHelper(
                client_encryption = MongoDBConnection.encryption_setup(),
                key_id = MongoDBConnection.get_data_key()
            )

    def create_indexes(self, indexes):
        self.collection.create_index(indexes)

    def create(self, data):
        if self.encryption:
            data = self.encrypt_helper.encrypt_data(data)
        return self.collection.insert_one(data)

    def update(self, filter, data, upsert=False):
        return self.collection.find_one_and_update(
            filter,
            data,
            upsert=upsert,
            return_document=ReturnDocument.AFTER
        )

    def delete(self, filter):
        if self.encryption:
            self.encrypt_helper.encrypt_data(filter)
        return self.collection.delete_one(filter)

    def find(self, query):
        result = self.collection.find(query)
        if self.encryption:
            result = self.encrypt_helper.decrypt_data(result)
        return result

    def find_one(self, query):
        result=  self.collection.find_one(query)
        if self.encryption:
            result = self.encrypt_helper.decrypt_data(result)
        return result

    def aggregate(self, pip):
        result= self.collection.aggregate(pip)
        return result
    