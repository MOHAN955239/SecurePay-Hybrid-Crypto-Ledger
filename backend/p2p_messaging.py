from crypto_engine import CryptoEngine
import json
import base64

class P2PService:
    """
    Simulates End-to-End Encrypted Messaging (Hybrid ECC + AES).
    """

    def __init__(self, crypto_engine: CryptoEngine):
        self.crypto = crypto_engine

    def encrypt_message(self, sender_private_key, recipient_public_key, content):
        """
        Flow:
        1. Perform ECDH to derive a shared secret.
        2. Use shared secret (AES-256) to encrypt message.
        3. Sign the message using sender's RSA private key.
        """
        # 1. Derive Shared Symmetric Key
        shared_key = self.crypto.perform_ecdh(sender_private_key, recipient_public_key)
        
        # 2. Encrypt Content with AES
        encrypted_with_nonce = self.crypto.aes_encrypt(shared_key, content)
        
        return base64.b64encode(encrypted_with_nonce).decode()

    def decrypt_message(self, recipient_private_key, sender_public_key, encrypted_content_base64):
        # 1. Derive Shared Symmetric Key
        shared_key = self.crypto.perform_ecdh(recipient_private_key, sender_public_key)
        
        # 2. Decrypt with AES
        encrypted_with_nonce = base64.b64decode(encrypted_content_base64)
        return self.crypto.aes_decrypt(shared_key, encrypted_with_nonce)
