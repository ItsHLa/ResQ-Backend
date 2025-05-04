import json
from typing import Union, Dict, List
from threading import Lock
from cryptography.hazmat.primitives.ciphers.aead import AESGCMSIV

from django.conf import settings

from .aes_gcm_siv import SecureDatabaseEncryptor

class EncryptorHelper:
    _instance = None
    _lock = Lock()
    
    def __new__(cls):
        with cls._lock:
            if cls._instance is None:
                cls._instance = super().__new__(cls)
                cls._instance._initialized = False
        return cls._instance
    
    def __init__(self):
        if not self._initialized:
            SecureDatabaseEncryptor.initialize()
            self._initialized = True

    def encrypt_data(self, data: Union[Dict, List, str, int, float, bool, None]) -> Union[Dict, List, str]:
        """
        Recursively encrypts data structure.
        """
        if settings.ENCRYPTON:
            try:
                if isinstance(data, dict):
                    return {key: self.encrypt_data(value) for key, value in data.items()}
                elif isinstance(data, list):
                    return [self.encrypt_data(item) for item in data]
                elif isinstance(data, str):
                    return SecureDatabaseEncryptor.deterministic_encrypt(data)
                else:
                    return data
            except Exception as e:
                raise EncryptionError(f"Failed to encrypt data: {str(e)}") from e
        return data

    def decrypt_data(self, data: Union[Dict, List, str, int, float, bool, None]) -> Union[Dict, List, str, int, float, bool, None]:
        """
        Recursively decrypts data structure.
        """
        if settings.ENCRYPTON:
            if isinstance(data, dict):
                return {key: self.decrypt_data(value) for key, value in data.items()}
            elif isinstance(data, list):
                return [self.decrypt_data(item) for item in data]
            elif isinstance(data, str):
                try:
                    return SecureDatabaseEncryptor.decrypt(data)
                except:
                    return data
            elif isinstance(data, (int, float, bool)):
                return data
            else:
                return str(data)
            
class EncryptionError(Exception):
    """Custom exception for encryption failures"""
    pass


class DecryptionError(Exception):
    """Custom exception for decryption failures"""
    pass
