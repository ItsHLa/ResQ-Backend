import base64
from typing import Union
from threading import Lock
from cryptography.hazmat.primitives.ciphers.aead import AESGCMSIV
from hashlib import sha256
from django.conf import settings


class SecureDatabaseEncryptor:
    _key = None
    _cipher = None
    _lock = Lock()
    
    @classmethod
    def initialize(cls):
        """Initialize the encryption key and cipher from Django settings"""
        with cls._lock:
            if cls._cipher is None:
                if not hasattr(settings, 'MY_ENCRYPTION_KEY'):
                    raise ValueError("MY_ENCRYPTION_KEY not found in Django settings")
                cls._key = base64.urlsafe_b64decode(settings.MY_ENCRYPTION_KEY.encode('utf-8'))
                cls._cipher = AESGCMSIV(cls._key)
    
    @classmethod
    def deterministic_encrypt(cls, plaintext: Union[str, bytes]) -> str:
        """Deterministic encryption (same input produces same output)"""
        cls.initialize()
        if isinstance(plaintext, str):
            plaintext = plaintext.encode('utf-8')
        nonce = sha256(plaintext).digest()[:12]
        ciphertext = cls._cipher.encrypt(nonce, plaintext, None)
        return base64.urlsafe_b64encode(nonce + ciphertext).decode('utf-8')
    
    @classmethod
    def decrypt(cls, encrypted_data: str) -> str:
        """Decrypt data"""
        cls.initialize()
        data = base64.urlsafe_b64decode(encrypted_data.encode('utf-8'))
        nonce, ciphertext = data[:12], data[12:]
        return cls._cipher.decrypt(nonce, ciphertext, None).decode('utf-8')