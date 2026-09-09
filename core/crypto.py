import os
import base64
from argon2.low_level import hash_secret_raw, Type
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

class VaultCrypto:
    """
    Handles all cryptographic operations for the password manager.
    Uses Argon2id for Key Derivation and AES-GCM for symmetric encryption.
    """
    
    def __init__(self):
        # Argon2 Parameters
        self.time_cost = 2       # Number of iterations
        self.memory_cost = 65536 # Memory to use in KiB (64MB)
        self.parallelism = 4     # Number of threads
        self.hash_len = 32       # We need 32 bytes (256 bits) for AES-256

    def _derive_key(self, master_password: str, salt: bytes) -> bytes:
        """
        Derives a 256-bit key from the master password using Argon2id.
        """
        # We use Argon2id as it is highly resistant to both GPU cracking and side-channel attacks.
        return hash_secret_raw(
            secret=master_password.encode('utf-8'),
            salt=salt,
            time_cost=self.time_cost,
            memory_cost=self.memory_cost,
            parallelism=self.parallelism,
            hash_len=self.hash_len,
            type=Type.ID
        )

    def encrypt_vault(self, master_password: str, plain_text_data: str) -> str:
        """
        Encrypts the JSON string containing all vault data.
        Returns a Base64 encoded string containing: Salt + IV + Ciphertext.
        """
        # 1. Generate a random 16-byte salt for Argon2
        salt = os.urandom(16)
        
        # 2. Derive the 256-bit encryption key
        key = self._derive_key(master_password, salt)
        
        # 3. Initialize AES-GCM with the derived key
        aesgcm = AESGCM(key)
        
        # 4. Generate a random 12-byte IV (Nonce) for AES-GCM
        iv = os.urandom(12)
        
        # 5. Encrypt the actual data
        ciphertext = aesgcm.encrypt(iv, plain_text_data.encode('utf-8'), None)
        
        # 6. Package everything together and encode it to Base64 for safe storage
        packed_data = salt + iv + ciphertext
        return base64.b64encode(packed_data).decode('utf-8')

    def decrypt_vault(self, master_password: str, encrypted_b64_data: str) -> str:
        """
        Decrypts a Base64 encoded vault string back into plain text JSON.
        """
        # 1. Decode from Base64 back to raw bytes
        packed_data = base64.b64decode(encrypted_b64_data)
        
        # 2. Extract the components based on known lengths
        salt = packed_data[:16]       # First 16 bytes
        iv = packed_data[16:28]       # Next 12 bytes
        ciphertext = packed_data[28:] # The rest is the encrypted data
        
        # 3. Re-derive the exact same key using the extracted salt and provided password
        key = self._derive_key(master_password, salt)
        
        # 4. Decrypt using AES-GCM
        aesgcm = AESGCM(key)
        decrypted_bytes = aesgcm.decrypt(iv, ciphertext, None)
        
        return decrypted_bytes.decode('utf-8')




# === Quick Test ===
if __name__ == "__main__":
    crypto = VaultCrypto()
    master = "MySecretPassword"
    
    # In reality, this would be a large JSON string containing all your saved accounts
    dummy_vault_data = '{"facebook": {"user": "me", "pass": "123"}, "google": {"user": "me@gmail", "pass": "abc"}}'
    
    print("Encrypting vault...")
    encrypted = crypto.encrypt_vault(master, dummy_vault_data)
    print(f"Encrypted payload:\n{encrypted[:50]}...[TRUNCATED]")
    
    print("\nDecrypting vault...")
    decrypted = crypto.decrypt_vault(master, encrypted)
    print(f"Recovered data: {decrypted}")