from pymongo.encryption import ClientEncryption
from bson.binary import Binary


class CSFLEHelper:
    def __init__(self, client_encryption: ClientEncryption, key_id, algorithm="AEAD_AES_256_CBC_HMAC_SHA_512-Deterministic"):
        self.client_encryption = client_encryption
        self.key_id = key_id
        print("key_id type:", type(key_id))
        print("key_id:", key_id)
        self.algorithm = algorithm

    def encrypt_data(self, data):
        """
        Recursively encrypts all string values in the data structure (dicts/lists).
        """
        if isinstance(data, dict):
            return {key: self.encrypt_data(value) for key, value in data.items()}

        elif isinstance(data, list):
            return [self.encrypt_data(item) for item in data]

        elif isinstance(data, str):
            return self.client_encryption.encrypt(data, key_id=self.key_id, algorithm=self.algorithm)

        else:
            return data  

    def decrypt_data(self, data):
        """
        Recursively decrypts all Binary (encrypted) values in the data structure.
        """
        if isinstance(data, dict):
            return {key: self.decrypt_data(value) for key, value in data.items()}

        elif isinstance(data, list):
            return [self.decrypt_data(item) for item in data]

        elif isinstance(data, Binary):
            try:
                return self.client_encryption.decrypt(data)
            except Exception:
                return data  

        else:
            return data
