# Vaultline - Password Manager

Vaultline is a local desktop password manager built with Python. It provides a dark graphical interface for creating and managing credentials while encrypting the entire vault on disk.

The application does not require a server, account, or internet connection. Data is stored locally in `passwords.vault`.

## Features

- Create and unlock a password vault with a master password.
- Encrypt every account with Argon2id and AES-256-GCM.
- Create, search, edit, reveal, copy, and delete accounts.
- Generate cryptographically secure passwords.
- Choose uppercase letters, lowercase letters, numbers, and symbols.
- Select password lengths from 4 to 30 characters.
- Calculate available combinations in real time.
- Use a special Exercise 3 mode that creates a 6-character password:
  - the first character is an uppercase letter;
  - at least one character is a number;
  - total valid combinations: `26 × (36^5 - 26^5)`.
- Change the master password and re-encrypt the complete vault.
- Configure automatic locking from 1 to 30 minutes of inactivity.
- Lock the vault immediately from the sidebar.

## Technologies

| Technology | Purpose |
| --- | --- |
| Python | Main application language |
| CustomTkinter | Modern desktop interface |
| Tkinter | Native Python graphical framework |
| Argon2 | Argon2id key derivation |
| Cryptography | AES-256-GCM encryption |
| `secrets` | Cryptographically secure password generation |
| UUID | Unique account identifiers |
| JSON | In-memory and encrypted-vault storage structure |

## Dependencies

The dependencies are declared in `requirements.txt`:

```text
argon2-cffi
cryptography
customtkinter
```

## Requirements

- Python 3.10 or newer is recommended.
- Tkinter support must be available.
- The application folder must be writable because it creates and updates `passwords.vault`.
- A desktop environment that supports graphical Python applications.

When installing Python on Windows, enable Tcl/Tk support.

## Installation

Open PowerShell in the project directory:

```powershell
cd C:\Users\ASUS\Desktop\Proyectos\Password-Manager
```

Create a virtual environment:

```powershell
py -m venv .venv
```

Activate it:

```powershell
.venv\Scripts\Activate.ps1
```

If script execution is disabled, allow activation for the current PowerShell process:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

Upgrade `pip` and install the dependencies:

```powershell
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

## Running the Application

With the virtual environment active, run:

```powershell
python ui\app.py
```

The module form is also supported:

```powershell
python -m ui.app
```

## First Run

When `passwords.vault` does not exist, Vaultline displays the vault creation screen:

1. Enter a master password.
2. Select **Establecer contraseña**.
3. The application creates an encrypted, empty vault.

The master password is required to decrypt the vault. There is no automatic recovery if it is lost.

## Using the Application

### Create an Account

1. Select **Crear contraseña**.
2. Enter the website and username or email.
3. Choose one or more character types.
4. Adjust the password length.
5. Select **Crear contraseña**.

The account is added to the in-memory vault and immediately persisted to disk.

### Manage Accounts

In the **Bóveda** view, you can:

- search by website or username;
- press and hold the eye button to reveal a password;
- copy a password to the clipboard;
- edit the website, username, or password;
- delete an account after confirmation.

### Change the Master Password

1. Open **Configuración**.
2. Enter the new password twice.
3. Select **Cambiar contraseña maestra**.

The new master password must contain at least 8 characters. The full vault is re-encrypted with the new key.

### Configure Automatic Locking

In **Configuración**, choose 1, 5, 10, 15, or 30 minutes. Keyboard and mouse activity reset the timer.

Use **Bloquear ahora** in the sidebar to lock immediately.

## Project Structure

```text
Password-Manager/
├── ui/
│   ├── app.py             # Graphical interface and navigation
│   └── __init__.py
├── core/
│   ├── crypto.py          # Argon2id key derivation and AES-GCM
│   ├── storage.py         # Local vault file operations
│   ├── generator.py       # Secure password generation
│   └── __init__.py
├── main.py                # Application controller
├── passwords.vault        # Encrypted local vault
├── requirements.txt       # Python dependencies
├── .gitignore
└── README.md
```

## Internal Architecture

### Controller

`main.py` contains `PasswordManagerApp`, which coordinates:

- cryptography;
- vault storage;
- account management;
- settings;
- master-password changes;
- password generation.

### Storage

`core/storage.py` reads and writes `passwords.vault`.

The file is a JSON envelope containing an update timestamp and a Base64-encoded encrypted payload:

```json
{
  "last_updated": "2026-12-12T21:25:09",
  "encrypted_payload": "..."
}
```

### Encryption

`core/crypto.py` implements the following process:

1. Generate a random 16-byte salt.
2. Derive a 256-bit key using Argon2id.
3. Generate a random 12-byte nonce.
4. Encrypt the serialized JSON with AES-GCM.
5. Store the salt, nonce, and ciphertext in Base64.

The Argon2 parameters are:

- time cost: `2`
- memory cost: `64 MiB`
- parallelism: `4`
- derived-key length: `32 bytes`

AES-GCM provides both confidentiality and integrity. Modifying or corrupting the ciphertext makes the vault fail to decrypt.

### Password Generation

`core/generator.py` uses `secrets.choice` and `secrets.SystemRandom().shuffle` instead of the non-cryptographic `random` module.

- Each selected character category is guaranteed to contain at least one character.
- Normal combinations are calculated as `base^length`.
- Exercise 3 is calculated as `26 × (36^5 - 26^5)`.

## Security and Backups

- Use a long, unique master password.
- Keep an external backup of `passwords.vault`.
- Never upload the vault to a public repository or shared folder.
- The file is excluded by `.gitignore`.
- Data is not synchronized between devices.
- Account data is plaintext only in memory while the vault is unlocked.
- Keep automatic locking enabled.
- Back up the vault before changing the master password.
- Update Python and dependencies regularly.

## Troubleshooting

### Tkinter is missing

Tkinter is included with many standard Python installations. If it is missing, reinstall Python and include Tcl/Tk support.

### Dependency installation fails

Upgrade `pip` and reinstall:

```powershell
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

### Master password is incorrect

Check capitalization, spaces, and keyboard layout. A lost master password cannot be recovered automatically.

### The vault cannot be read

The file may be corrupted or modified. Restore a previous copy of `passwords.vault` if available.

### Changes cannot be saved

Verify that the project folder is writable and that `passwords.vault` is not locked by another process.

## Project Status

Vaultline is a local application with no backend, remote account, or synchronization. It does not currently include an automated test suite or executable packaging.
