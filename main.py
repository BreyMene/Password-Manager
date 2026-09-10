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
        self.storage = VaultStorage("passwords.vault")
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
                # Desciframos usando la contraseña maestra
                decrypted_json_str = self.crypto.decrypt_vault(self.master_password, encrypted_data)
                # Cargamos el JSON de texto plano a nuestro diccionario en memoria
                self.vault_data = json.loads(decrypted_json_str)
                print("[SUCCESS] Bóveda desbloqueada con éxito.")
            except Exception as e:
                # EN LUGAR DE CERRAR LA APP, LANZAMOS UN ERROR CAPTURABLE
                raise ValueError("Contraseña incorrecta. Inténtalo de nuevo.")
        else:
            print("[INFO] Primera vez. Creando bóveda nueva con la contraseña ingresada.")
            # Guardamos la bóveda vacía inmediatamente para establecer la contraseña
            self._save_vault()

        self.vault_data.setdefault("settings", {})


    def _save_vault(self):
        """Encrypts the current in-memory state and writes it to disk."""
        # 1. Convert the in-memory state to text (JSON string)
        plain_text_json = json.dumps(self.vault_data)
        
        # 2. Encrypt the text
        encrypted_data = self.crypto.encrypt_vault(self.master_password, plain_text_json)
        
        # 3. Save the result to disk
        self.storage.save(encrypted_data)
        print("[SUCCESS] Bóveda encriptada y guardada en el disco.")

    def get_setting(self, name: str, default=None):
        """Returns a persisted vault setting or its default value."""
        return self.vault_data.get("settings", {}).get(name, default)

    def save_setting(self, name: str, value) -> None:
        """Persists one setting inside the encrypted vault."""
        self.vault_data.setdefault("settings", {})[name] = value
        self._save_vault()

    def change_master_password(self, new_password: str) -> None:
        """Re-encrypts the current vault with a new master password."""
        if len(new_password) < 8:
            raise ValueError("La nueva contraseña debe tener al menos 8 caracteres.")
        previous_password = self.master_password
        self.master_password = new_password
        try:
            self._save_vault()
        except Exception:
            self.master_password = previous_password
            raise


    # ==========================================
    # --- Public API (Called by the UI) ---
    # ==========================================

    def add_account(self, site: str, username: str, password_length: int = 16, upper: bool = True, lower: bool = True, number: bool = True, symbol: bool = True):
        """Generates a secure password and adds the account to the vault."""
        # 1. Generate the secure password
        new_password = self.generator.generate(
            length=password_length,
            use_upper=upper,
            use_lower=lower,
            use_numbers=number,
            use_symbols=symbol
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

    def update_account(self, account_id: str, site: str, username: str, password: str = None) -> None:
        """Updates account data and persists the vault."""
        for account in self.vault_data.get("accounts", []):
            if account.get("id") == account_id:
                account["site"] = site
                account["username"] = username
                if password is not None:
                    account["password"] = password
                self._save_vault()
                return

        raise ValueError("La cuenta seleccionada ya no existe.")

    def delete_account(self, account_id: str) -> None:
        """Deletes an account by id and persists the vault."""
        accounts = self.vault_data.get("accounts", [])
        remaining_accounts = [account for account in accounts if account.get("id") != account_id]

        if len(remaining_accounts) == len(accounts):
            raise ValueError("La cuenta seleccionada ya no existe.")

        self.vault_data["accounts"] = remaining_accounts
        self._save_vault()

