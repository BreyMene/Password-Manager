import sys
import os

# Esto le dice a Python: "Añade la carpeta padre a los lugares donde buscas archivos"
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import customtkinter as ctk
from main import PasswordManagerApp 

# Configuración básica de la ventana
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

class GestorUI(ctk.CTk):
    def __init__(self):
        super().__init__()
        
        self.title("Mi Gestor de Contraseñas Seguro")
        self.geometry("400x300")
        
        self.app_core = None # Aquí guardaremos la instancia de main.py
        
        # Iniciar mostrando la pantalla de Login
        self.mostrar_pantalla_login()

    def mostrar_pantalla_login(self):
        """Construye y muestra la pantalla para pedir la clave maestra."""
        self.login_frame = ctk.CTkFrame(self)
        self.login_frame.pack(pady=40, padx=40, fill="both", expand=True)

        titulo = ctk.CTkLabel(self.login_frame, text="Bóveda Bloqueada", font=("Arial", 20, "bold"))
        titulo.pack(pady=20)

        # Campo de contraseña
        self.entry_clave = ctk.CTkEntry(self.login_frame, placeholder_text="Contraseña Maestra", show="*")
        self.entry_clave.pack(pady=10, padx=20, fill="x")

        self.label_error = ctk.CTkLabel(self.login_frame, text="", text_color="red")
        self.label_error.pack()

        btn_desbloquear = ctk.CTkButton(self.login_frame, text="Desbloquear", command=self.intentar_desbloqueo)
        btn_desbloquear.pack(pady=20)

    def intentar_desbloqueo(self):
        """Captura la clave, intenta abrir la bóveda y cambia de pantalla si hay éxito."""
        clave_ingresada = self.entry_clave.get()
        
        try:
            self.app_core = PasswordManagerApp(clave_ingresada)
            
            # Si pasa de la línea anterior, la clave es correcta. Destruimos el login.
            self.login_frame.destroy()
            self.mostrar_pantalla_principal()
            
        except Exception as e:
            # Si hay un error, comprobamos si la etiqueta de error aún existe en la pantalla
            # antes de intentar modificarla (para evitar el error fantasma de Tkinter).
            if self.label_error.winfo_exists():
                self.label_error.configure(text="Contraseña incorrecta o bóveda corrupta")
                self.entry_clave.delete(0, 'end')
            else:
                print(f"Error interno: {e}")

    def mostrar_pantalla_principal(self):
        """Construye el dashboard una vez que la bóveda está abierta en RAM."""
        self.geometry("700x500") 
        
        self.main_frame = ctk.CTkFrame(self)
        self.main_frame.pack(pady=20, padx=20, fill="both", expand=True)
        
        titulo = ctk.CTkLabel(self.main_frame, text="Tus Contraseñas Seguras", font=("Arial", 24, "bold"))
        titulo.pack(pady=10)
        
        # Contenedor con scroll (barra de desplazamiento)
        self.scroll_frame = ctk.CTkScrollableFrame(self.main_frame)
        self.scroll_frame.pack(pady=10, padx=10, fill="both", expand=True)

        # Extraer las cuentas de la memoria
        cuentas = self.app_core.vault_data.get("accounts", [])
        
        if not cuentas:
            lbl_vacio = ctk.CTkLabel(self.scroll_frame, text="Tu bóveda está vacía.", text_color="gray")
            lbl_vacio.pack(pady=40)
        else:
            for cuenta in cuentas:
                fila = ctk.CTkFrame(self.scroll_frame)
                fila.pack(fill="x", pady=5, padx=5)
                
                info_texto = f"🌐 {cuenta['site']}  |  👤 {cuenta['username']}  |  🔑 {cuenta['password']}"
                lbl_info = ctk.CTkLabel(fila, text=info_texto, font=("Courier", 13))
                lbl_info.pack(side="left", padx=15, pady=10)

        # Botón para salir
        btn_cerrar = ctk.CTkButton(self.main_frame, text="Cerrar Bóveda (Salir)", 
                                   command=self.destroy, fg_color="#C62828", hover_color="#b71c1c")
        btn_cerrar.pack(side="bottom", pady=15)


if __name__ == "__main__":
    app = GestorUI()
    app.mainloop()