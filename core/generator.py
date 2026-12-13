import secrets
import string

class PasswordGenerator:
    """
    Responsible only for generating cryptographically secure passwords
    based on specific rules.
    """
    
    def __init__(self):
        self.upper = string.ascii_uppercase
        self.lower = string.ascii_lowercase
        self.numbers = string.digits
        self.symbols = "!@#$%^&*()_+-=[]{}|;:,.<>?"

    def generate(self, length: int, use_upper: bool, use_lower: bool, 
                 use_numbers: bool, use_symbols: bool) -> str:
        
        pool = ""
        mandatory_chars = []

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


        if not pool:
            raise ValueError("Debes seleccionar al menos un tipo de carácter.")
        if length < len(mandatory_chars):
            raise ValueError(f"La longitud mínima para esta configuración es {len(mandatory_chars)}.")


        remaining_length = length - len(mandatory_chars)
        password_chars = mandatory_chars + [secrets.choice(pool) for _ in range(remaining_length)]


        secrets.SystemRandom().shuffle(password_chars)

        return "".join(password_chars)


#-*-*-*-*-*-*-*-*-*-*-*-*-*-Caso Especial Ejercicio 3*-*-*-*-*-*-*-*-*-*-*-*-*-*-*-*-*-*-*-*-*-*

    def generate_ejercicio_3(self) -> str:
        """
        Genera una clave de 6 caracteres exacta al problema matemático:
        - Mayúsculas y dígitos permitidos.
        - Empieza obligatoriamente con letra.
        - Contiene al menos un dígito.
        """
        # Regla 3: El primer carácter debe ser una letra obligatoriamente
        primer_caracter = secrets.choice(self.upper)
        
        # El resto puede ser cualquier combinación de letras y números
        pool_restante = self.upper + self.numbers
        
        while True:
            # Generamos los 5 caracteres que faltan
            resto = "".join(secrets.choice(pool_restante) for _ in range(5))
            
            # Regla 2: un digito minimo
            if any(c in self.numbers for c in resto):
                return primer_caracter + resto
            
            # Si el código llega aquí, significa que salieron 5 letras seguidas.
            # El bucle while True hará que lo intente de nuevo instantáneamente.
    
    def contar_combinaciones_ejercicio_3(self) -> int:
        """
        Calcula el total exacto de contraseñas válidas del Ejercicio 3:
        - 1ª posición: 26 letras.
        - 5 posiciones restantes: 36 opciones cada una (letras + números).
        - Se descartan las combinaciones en las que el resto son solo letras.
        """
        return 26 * (36 ** 5 - 26 ** 5)

#-*-*-*-*-*-*-*-*-*-*-*-*-*-*-*-*-*-*-*-*-*-*-*-*-*-*-*-*-*-*-*-*-*-*-*-*-*-*-*-*-*-*-*-*-*-*-*-
