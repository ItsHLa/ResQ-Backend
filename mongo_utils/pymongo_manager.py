from pymongo import ReturnDocument
from mongo_utils.pymongo_csfle import MongoDBCryptoConnection

class PyMongoManager:

    def __init__(self, 
                collection_name,
                enable_encryption = False,
                encrypted_fields_map = None,
                *args, **kwargs):
        if encrypted_fields_map is None:
            encrypted_fields_map = {}
        print(encrypted_fields_map)
        self.connection =MongoDBCryptoConnection(
            collection_name=collection_name,
            enable_encryption=enable_encryption,
            encrypted_fields_map = encrypted_fields_map)

        self.collection = self.connection.get_collection(collection_name)

    def create_indexes(self, indexes):
        self.collection.create_index(indexes)

    def create(self, data):
        return self.collection.insert_one(data)

    def update(self, filter, data, upsert=False):
        return self.collection.find_one_and_update(
            filter,
            data,
            upsert=upsert,
            return_document=ReturnDocument.AFTER
        )

    def delete(self, filter):
        return self.collection.delete_one(filter)

    def find(self, query):
        return self.collection.find(query)

    def find_one(self, query):
        return self.collection.find_one(query)

    def aggregate(self, pip):
        return self.collection.aggregate(pip)
    
    def close(self):
        self.connection.close()