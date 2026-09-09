import json
import os
import uuid

# Import from core modules
from core.generator import PasswordGenerator
from core.crypto import VaultCrypto
from core.storage import VaultStorage

class PasswordManagerApp:
    """
    Main controller for the application. Orchestrates the interaction
    between storage, cryptography, and logic.
    """
    def __init__(self, master_password: str):
        self.master_password = master_password
        
        # 1. Initialize modules
        self.crypto = VaultCrypto()
        self.storage = VaultStorage("my_passwords.vault")
        self.generator = PasswordGenerator()
        
        # 2. Internal state (The vault in RAM, in plain text)
        self.vault_data = {"accounts": []}
        
        # 3. try to load existing vault from disk if it exists
        self._load_vault()

    def _load_vault(self):
        """Loads and decrypts the vault from disk if it exists."""
        if self.storage.vault_exists():
            print("[INFO] Bóveda existente encontrada. Intentando descifrar...")
            try:
                encrypted_data = self.storage.load()
                # Unpack and decrypt the vault using the provided master password
                decrypted_json_str = self.crypto.decrypt_vault(self.master_password, encrypted_data)
                # Load the decrypted JSON string into the in-memory vault_data
                self.vault_data = json.loads(decrypted_json_str)
                print("[SUCCESS] Bóveda desbloqueada con éxito.")
            except Exception as e:
                # If this fails, Argon2 or AES will raise an error.
                print(f"[ERROR] Falló al abrir la bóveda. ¿Contraseña incorrecta? Detalles: {e}")
                # Stop the application to prevent further access
                raise SystemExit("Cerrando aplicación por seguridad.")
        else:
            print("[INFO] No se encontró una bóveda. Se creará una nueva al guardar.")

    def _save_vault(self):
        """Encrypts the current in-memory state and writes it to disk."""
        # 1. Convert the in-memory state to text (JSON string)
        plain_text_json = json.dumps(self.vault_data)
        
        # 2. Encrypt the text
        encrypted_data = self.crypto.encrypt_vault(self.master_password, plain_text_json)
        
        # 3. Save the result to disk
        self.storage.save(encrypted_data)
        print("[SUCCESS] Bóveda encriptada y guardada en el disco.")


    # ==========================================
    # --- Public API (Called by the UI) ---
    # ==========================================

    def add_account(self, site: str, username: str, password_length: int = 16):
        """Generates a secure password and adds the account to the vault."""
        # 1. Generate the secure password
        new_password = self.generator.generate(
            length=password_length,
            use_upper=True,
            use_lower=True,
            use_numbers=True,
            use_symbols=True
        )
        
        # 2. Add the account to the in-memory dictionary
        account_entry = {
            "id": str(uuid.uuid4()),
            "site": site,
            "username": username,
            "password": new_password
        }
        self.vault_data["accounts"].append(account_entry)
        
        print(f"[INFO] Cuenta agregada: {site} ({username}) -> Clave: {new_password}")
        
        # 3. Save the updated state to disk immediately
        self._save_vault()

    def list_accounts(self):
        """Prints all accounts currently in the vault."""
        accounts = self.vault_data.get("accounts", [])
        if not accounts:
            print("La bóveda está vacía.")
            return

        print("\n--- TUS CONTRASEÑAS ---")
        for acc in accounts:
            print(f"- Sitio: {acc['site']} | Usuario: {acc['username']} | Clave: {acc['password']}")
        print("-----------------------\n")


# === Usage simulation (as if it were the UI) ===
if __name__ == "__main__":
    # 1. The user opens the app and enters the master password at login
    MASTER_PASSWORD = "MiClaveSuperFuerte_2026!"
    
    print("--- Iniciando Gestor de Contraseñas ---")
    app = PasswordManagerApp(MASTER_PASSWORD)
    
    # 2. The user clicks the "Add Account" button in the interface
    print("\n[Simulando Interfaz: Usuario añade GitHub]")
    app.add_account("github.com", "dev_user", password_length=20)
    
    # 3. The user adds another account
    print("\n[Simulando Interfaz: Usuario añade Reddit]")
    app.add_account("reddit.com", "anon123", password_length=14)
    
    # 4. The user wants to view all passwords
    print("\n[Simulando Interfaz: Usuario abre la lista de cuentas]")
    app.list_accounts()
    
    print("--- Sesión Finalizada ---")