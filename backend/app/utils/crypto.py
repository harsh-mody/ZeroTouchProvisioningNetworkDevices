from cryptography.fernet import Fernet
from app.config import settings
import base64

cipher_suite = Fernet(settings.encryption_key.encode() if isinstance(settings.encryption_key, str) else settings.encryption_key)


def encrypt(plaintext: str) -> str:
    """Encrypt plaintext string"""
    if not plaintext:
        return None
    return cipher_suite.encrypt(plaintext.encode()).decode()


def decrypt(ciphertext: str) -> str:
    """Decrypt ciphertext string"""
    if not ciphertext:
        return None
    return cipher_suite.decrypt(ciphertext.encode()).decode()
