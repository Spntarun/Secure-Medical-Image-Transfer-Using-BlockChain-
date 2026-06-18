import hashlib
from cryptography.fernet import Fernet
import os

class Encryption:
    def __init__(self):
        self.cipher = None
        self.load_or_create_key()
    
    def load_or_create_key(self):
        key_file = 'secret.key'
        if os.path.exists(key_file):
            with open(key_file, 'rb') as f:
                key = f.read()
        else:
            key = Fernet.generate_key()
            with open(key_file, 'wb') as f:
                f.write(key)
        self.cipher = Fernet(key)
    
    def encrypt_file(self, file_path):
        with open(file_path, 'rb') as f:
            data = f.read()
        encrypted_data = self.cipher.encrypt(data)
        return encrypted_data
    
    def decrypt_file(self, encrypted_data):
        decrypted_data = self.cipher.decrypt(encrypted_data)
        return decrypted_data
    
    def compute_hash(self, file_path):
        sha256_hash = hashlib.sha256()
        with open(file_path, 'rb') as f:
            for byte_block in iter(lambda: f.read(4096), b""):
                sha256_hash.update(byte_block)
        return sha256_hash.hexdigest()
    
    def compute_hash_from_bytes(self, data):
        sha256_hash = hashlib.sha256()
        sha256_hash.update(data)
        return sha256_hash.hexdigest()
