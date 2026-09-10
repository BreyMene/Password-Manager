import json
import os
from datetime import datetime

class VaultStorage:
    """
    Handles reading and writing the encrypted vault to the local file system.
    It wraps the encrypted payload in a JSON envelope to store metadata.
    """
    
    def __init__(self, filepath: str = "passwords.vault"):
        self.filepath = filepath

    def vault_exists(self) -> bool:
        """
        Checks if the vault file already exists on the disk.
        """
        return os.path.exists(self.filepath)

    def save(self, encrypted_data: str) -> None:
        """
        Wraps the encrypted Base64 string in a JSON structure and saves it to disk.
        """
        payload = {
            "last_updated": datetime.now().isoformat(),
            "encrypted_payload": encrypted_data
        }
        
        # Write to file (w mode overwrites the previous version safely)
        with open(self.filepath, 'w', encoding='utf-8') as file:
            json.dump(payload, file, indent=4)

    def load(self) -> str:
        """
        Reads the vault file from disk, parses the JSON, and returns the encrypted data.
        Raises FileNotFoundError if the vault doesn't exist.
        """
        if not self.vault_exists():
            raise FileNotFoundError(f"The vault file '{self.filepath}' was not found.")
            
        with open(self.filepath, 'r', encoding='utf-8') as file:
            try:
                payload = json.load(file)
                # Return only the encrypted string to be processed by crypto.py
                return payload.get("encrypted_payload", "")
            except json.JSONDecodeError:
                raise ValueError("The vault file is corrupted or not a valid JSON.")