import secrets
import string

class PasswordGenerator:
    """
    Responsible only for generating cryptographically secure passwords
    based on specific rules.
    """
    
    def __init__(self):
        # Available character sets
        self.upper = string.ascii_uppercase
        self.lower = string.ascii_lowercase
        self.numbers = string.digits
        self.symbols = "!@#$%^&*()_+-=[]{}|;:,.<>?"

    def generate(self, length: int, use_upper: bool, use_lower: bool, 
                 use_numbers: bool, use_symbols: bool) -> str:
        
        pool = ""
        mandatory_chars = []

        # 1. Build character pool and ensure at least 1 of each selected type
        if use_upper:
            pool += self.upper
            mandatory_chars.append(secrets.choice(self.upper))
        if use_lower:
            pool += self.lower
            mandatory_chars.append(secrets.choice(self.lower))
        if use_numbers:
            pool += self.numbers
            mandatory_chars.append(secrets.choice(self.numbers))
        if use_symbols:
            pool += self.symbols
            mandatory_chars.append(secrets.choice(self.symbols))

        # Basic validation
        if not pool:
            raise ValueError("Debes seleccionar al menos un tipo de carácter.")
        if length < len(mandatory_chars):
            raise ValueError(f"La longitud mínima para esta configuración es {len(mandatory_chars)}.")

        # 2. fill the rest of the password length with random choices from the pool
        remaining_length = length - len(mandatory_chars)
        password_chars = mandatory_chars + [secrets.choice(pool) for _ in range(remaining_length)]

        # 3. shuffle the resulting password to avoid predictable patterns
        # secrets.SystemRandom() makes the 'shuffle'
        secrets.SystemRandom().shuffle(password_chars)

        return "".join(password_chars)




# === Functional test (simulating the graphical interface) ===
if __name__ == "__main__":
    generador = PasswordGenerator()
    
    # Simulate the user selecting the checkboxes in the UI
    clave = generador.generate(
        length=20,
        use_upper=True,
        use_lower=True,
        use_numbers=True,
        use_symbols=True
    )
    
    print(f"Contraseña generada: {clave}")