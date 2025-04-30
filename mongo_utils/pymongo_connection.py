import logging
from bson import UUID_SUBTYPE,Binary
from pymongo import MongoClient
from django.conf import settings
from pymongo.encryption import ClientEncryption
from pymongo.encryption_options import AutoEncryptionOpts
from bson.binary import STANDARD
from bson.codec_options import CodecOptions

logging.getLogger("pymongo").setLevel(logging.WARNING)

class MongoDBConnection:
    _client = None
    _master_key = None
    _data_key = None
    _kms_providers = None
    _client_encryption = None
    _key_vault_namespace = "encryption.__keyVault"
    _keys_file_path = "keys.bin"

    @classmethod
    def get_kms_providers(cls):
        if cls._kms_providers is None:
            with open(cls._keys_file_path, "rb") as f:
                binary_data = f.read()
            cls._master_key = binary_data[:96]  
            cls._data_key = Binary(binary_data[96:], UUID_SUBTYPE)
            cls._kms_providers = {
                "local": {"key": cls._master_key}
            }
        return cls._kms_providers

    @classmethod
    def encryption_setup(cls):
        if cls._client_encryption is None:
            cls._client_encryption = ClientEncryption(
                kms_providers=cls.get_kms_providers(),
                key_vault_namespace=cls._key_vault_namespace,
                key_vault_client=cls.get_client(),
                codec_options=CodecOptions(uuid_representation=STANDARD)
            )
        return cls._client_encryption

    @classmethod
    def get_client(cls):
        if cls._client is None:
            cls._client = MongoClient(settings.MONGO_URI)
        return cls._client

    @classmethod
    def get_db(cls):
        return cls.get_client()[settings.MONGO_DB_NAME]

    @classmethod
    def get_collection(cls, collection_name):
        return cls.get_db()[collection_name]

    @classmethod
    def close(cls):
        if cls._client:
            cls._client.close()
            cls._client = None
        cls._client_encryption = None
        cls._kms_providers = None
        cls._master_key = None
    
    @classmethod
    def get_data_key(cls):
        if cls._data_key is None:
            cls.get_kms_providers() 
        return cls._data_key
 
