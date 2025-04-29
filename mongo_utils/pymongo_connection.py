from pymongo import MongoClient
from pymongo.encryption import AutoEncryptionOpts, ClientEncryption
from bson import UUID_SUBTYPE
from bson.codec_options import CodecOptions
from django.conf import settings

class MongoDBCryptoConnection:
    _instances = {}  

    def __new__(cls, collection_name, enable_encryption=False, *args, **kwargs):
        key = (collection_name, enable_encryption)
        if key not in cls._instances:
            instance = super().__new__(cls)
            cls._instances[key] = instance
        return cls._instances[key]

    def __init__(self, 
                 collection_name: str, 
                 db_name: str = settings.MONGO_DB_NAME, 
                 uri: str = settings.MONGO_URI, 
                 encrypted_fields_map: dict = None, 
                 enable_encryption: bool = False):
        if hasattr(self, "_initialized") and self._initialized:
            return  

        self.uri = uri
        self.db_name = db_name
        self.collection_name = collection_name
        self.enable_encryption = enable_encryption
        self.encrypted_fields_map_input = encrypted_fields_map or {}

        with open("keys.bin", "rb") as f:
            binary_data = f.read()
        self.master_key = binary_data[:96]
        self.kms_providers = {
            "local": {"key": self.master_key}
        }

        self.key_vault_namespace = "encryption.__keyVault"
        self.key_vault_client = MongoClient(self.uri)

        self.client = MongoClient(
            self.uri,
            auto_encryption_opts=self._create_auto_encryption_opts()
        ) if self.enable_encryption else MongoClient(self.uri)

        self.db = self.client[self.db_name]
        self.collection = self.db[self.collection_name]
        self._initialized = True

    def get_collection(self, collection_name=None):
        return self.collection if collection_name is None else self.db[collection_name]

    def _create_auto_encryption_opts(self):
        return AutoEncryptionOpts(
            kms_providers=self.kms_providers,
            key_vault_namespace=self.key_vault_namespace,
            encrypted_fields_map=self._create_encrypted_fields_map(),
            bypass_query_analysis=False
        )

    def _create_data_key(self, alt_name: str):
        client_encryption = ClientEncryption(
            self.kms_providers,
            self.key_vault_namespace,
            self.key_vault_client,
            CodecOptions(uuid_representation=UUID_SUBTYPE)
        )
        key = self.key_vault_client[
            self.key_vault_namespace.split(".")[0]
        ][
            self.key_vault_namespace.split(".")[1]
        ].find_one({"keyAltNames": alt_name})
        return key["_id"] if key else client_encryption.create_data_key("local", key_alt_names=[alt_name])

    def _create_encrypted_fields_map(self):
        fields_map = {
            f"{self.db_name}.{self.collection_name}": {
                "escCollection": "enxcol_.esc",
                "eccCollection": "enxcol_.ecc",
                "ecocCollection": "enxcol_.ecoc",
                "fields": []
            }
        }

        for field in self.encrypted_fields_map_input.get('fields', []):
            field_path = field.get("path")
            alt_name = f"{self.collection_name}_{field_path}_key"
            key_id = self._create_data_key(alt_name)

            field_map = {
                "path": field_path,
                "bsonType": field.get("bsonType"),
                "keyId": key_id
            }

            if "queries" in field:
                field_map["queries"] = field["queries"]

            fields_map[f"{self.db_name}.{self.collection_name}"]["fields"].append(field_map)

        return fields_map

    def close(self):
        self.client.close()
        self.key_vault_client.close()
