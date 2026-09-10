import sys
import os
from tkinter import messagebox

# Esto le dice a Python: "Añade la carpeta padre a los lugares donde buscas archivos"
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import customtkinter as ctk
from main import PasswordManagerApp 

MIN_PASSWORD_LENGTH = 4
MAX_PASSWORD_LENGTH = 30
SCIENTIFIC_NOTATION_LIMIT = 100_000_000_000_000
IDLE_TIMEOUT_MS = 5 * 60 * 1000
MASKED_PASSWORD = "••••••••"


def formatear_combinaciones(combinaciones: int) -> str:
    """Formatea cantidades grandes para que el texto siga siendo legible."""
    if combinaciones > SCIENTIFIC_NOTATION_LIMIT:
        mantisa, exponente = f"{combinaciones:.2e}".split("e")
        return f"{mantisa.replace('.', ',')} × 10^{int(exponente)}"

    return f"{combinaciones:,}".replace(",", ".")


# Configuración básica de la ventana
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

class GestorUI(ctk.CTk):
    def __init__(self):
        super().__init__()
        
        self.title("Mi Gestor de Contraseñas Seguro")
        self.geometry("400x300")
        
        self.app_core = None 
        self._idle_timer_id = None
        self.bind_all("<Key>", self.registrar_actividad, add="+")
        self.bind_all("<Motion>", self.registrar_actividad, add="+")
        self.bind_all("<Button>", self.registrar_actividad, add="+")
        
        # Verificamos si el archivo de la bóveda ya existe en el disco duro
        self.archivo_boveda = "passwords.vault"
        self.es_primera_vez = not os.path.exists(self.archivo_boveda)
        
        self.mostrar_pantalla_login()

    def mostrar_pantalla_login(self):
        """Construye y muestra la pantalla adaptada si es nuevo o ya tiene bóveda."""
        self.login_frame = ctk.CTkFrame(self)
        self.login_frame.pack(pady=40, padx=40, fill="both", expand=True)

        # Si es la primera vez, el texto será diferente
        if self.es_primera_vez:
            texto_titulo = "Bienvenido. Crea tu Bóveda"
            texto_boton = "Establecer Contraseña"
        else:
            texto_titulo = "Bóveda Bloqueada"
            texto_boton = "Desbloquear"

        titulo = ctk.CTkLabel(self.login_frame, text=texto_titulo, font=("Arial", 20, "bold"))
        titulo.pack(pady=20)

        self.entry_clave = ctk.CTkEntry(self.login_frame, placeholder_text="Contraseña Maestra", show="*")
        self.entry_clave.pack(pady=10, padx=20, fill="x")

        self.label_error = ctk.CTkLabel(self.login_frame, text="", text_color="red")
        self.label_error.pack()

        btn_desbloquear = ctk.CTkButton(self.login_frame, text=texto_boton, command=self.intentar_desbloqueo)
        btn_desbloquear.pack(pady=20)

    def intentar_desbloqueo(self):
        """Captura la clave, intenta abrir (o crear) la bóveda."""
        clave_ingresada = self.entry_clave.get()
        
        if not clave_ingresada:
            self.label_error.configure(text="Por favor, escribe una contraseña.")
            return

        try:
            # Aquí llamamos a main.py. Si la clave es mala, main.py nos lanzará un ValueError
            self.app_core = PasswordManagerApp(clave_ingresada)
            self.es_primera_vez = False
            
            self.login_frame.destroy()
            self.mostrar_pantalla_principal()
            
        except ValueError as error_personalizado:
            # Capturamos el error exacto que programamos en main.py y lo mostramos
            if self.label_error.winfo_exists():
                self.label_error.configure(text=str(error_personalizado))
                self.entry_clave.delete(0, 'end')
                
        except Exception as e:
            # Por si falla otra cosa (por ejemplo, archivo corrupto)
            if self.label_error.winfo_exists():
                self.label_error.configure(text="Error fatal al leer la bóveda.")

    def mostrar_pantalla_principal(self):
            """Construye el dashboard con el formulario dinámico y la lista de cuentas."""
            self.geometry("800x650") 
            
            self.main_frame = ctk.CTkFrame(self)
            self.main_frame.pack(pady=10, padx=20, fill="both", expand=True)
            
            titulo = ctk.CTkLabel(self.main_frame, text="Gestor de Contraseñas Seguras", font=("Arial", 22, "bold"))
            titulo.pack(pady=10)

            # --- SECCIÓN 1: FORMULARIO DE CREACIÓN ---
            form_frame = ctk.CTkFrame(self.main_frame, fg_color="transparent")
            form_frame.pack(fill="x", padx=10, pady=5)

            # Entradas de texto (Sitio y Usuario)
            self.entry_sitio = ctk.CTkEntry(form_frame, placeholder_text="Sitio Web (ej. GitHub)")
            self.entry_sitio.grid(row=0, column=0, padx=5, pady=5, sticky="ew")
            
            self.entry_usuario = ctk.CTkEntry(form_frame, placeholder_text="Usuario o Email")
            self.entry_usuario.grid(row=0, column=1, padx=5, pady=5, sticky="ew")
            form_frame.columnconfigure(0, weight=1)
            form_frame.columnconfigure(1, weight=1)

            # Variables de control dinámico
            self.var_length = ctk.IntVar(value=16)
            self.var_upper = ctk.BooleanVar(value=True)
            self.var_lower = ctk.BooleanVar(value=True)
            self.var_numbers = ctk.BooleanVar(value=True)
            self.var_symbols = ctk.BooleanVar(value=True)

            # Controles (Checkboxes y Slider)
            controls_frame = ctk.CTkFrame(self.main_frame)
            controls_frame.pack(fill="x", padx=10, pady=5)

            ctk.CTkCheckBox(controls_frame, text="ABC", variable=self.var_upper, command=self.actualizar_combinaciones).pack(side="left", padx=10, pady=10)
            ctk.CTkCheckBox(controls_frame, text="abc", variable=self.var_lower, command=self.actualizar_combinaciones).pack(side="left", padx=10)
            ctk.CTkCheckBox(controls_frame, text="123", variable=self.var_numbers, command=self.actualizar_combinaciones).pack(side="left", padx=10)
            ctk.CTkCheckBox(controls_frame, text="#$%", variable=self.var_symbols, command=self.actualizar_combinaciones).pack(side="left", padx=10)

            self.lbl_length = ctk.CTkLabel(controls_frame, text="Longitud: 16")
            self.lbl_length.pack(side="left", padx=(20, 5))
            
            slider_length = ctk.CTkSlider(controls_frame, from_=MIN_PASSWORD_LENGTH, to=MAX_PASSWORD_LENGTH, variable=self.var_length, command=self.actualizar_combinaciones)
            slider_length.pack(side="left", fill="x", expand=True, padx=10)

            # El Label dinámico matemático
            self.lbl_matematica = ctk.CTkLabel(self.main_frame, text="Combinaciones posibles: Calculando...", text_color="#4CAF50", font=("Arial", 12, "bold"))
            self.lbl_matematica.pack(pady=5)

            # Botón para guardar
            btn_guardar = ctk.CTkButton(self.main_frame, text="Generar y Guardar", command=self.guardar_nueva_cuenta)
            btn_guardar.pack(pady=10)

#-*-*-*-*-*-*-*-*-*-*-*-*-*-Caso Especial Ejercicio 3*-*-*-*-*-*-*-*-*-*-*-*-*-*-*-*-*-*-*-*-*-*

            btn_especial = ctk.CTkButton(self.main_frame, text="Generar Caso Especial (Ejercicio 3)", 
                                        command=self.guardar_caso_especial, 
                                        fg_color="#E67E22", hover_color="#D35400")
            btn_especial.pack(pady=5)

#-*-*-*-*-*-*-*-*-*-*-*-*-*-*-*-*-*-*-*-*-*-*-*-*-*-*-*-*-*-*-*-*-*-*-*-*-*-*-*-*-*-*-*-*-*-*-*-

            # --- SECCIÓN 2: LISTA DE CUENTAS ---
            busqueda_frame = ctk.CTkFrame(self.main_frame, fg_color="transparent")
            busqueda_frame.pack(fill="x", padx=10, pady=(8, 0))
            ctk.CTkLabel(busqueda_frame, text="Buscar:").pack(side="left", padx=(0, 8))
            self.var_busqueda = ctk.StringVar()
            self.var_busqueda.trace_add("write", lambda *_: self.refrescar_lista_cuentas())
            ctk.CTkEntry(
                busqueda_frame,
                textvariable=self.var_busqueda,
                placeholder_text="Sitio o usuario",
            ).pack(side="left", fill="x", expand=True)

            self.scroll_frame = ctk.CTkScrollableFrame(self.main_frame, label_text="Bóveda")
            self.scroll_frame.pack(pady=10, padx=10, fill="both", expand=True)

            # Botón para salir
            btn_cerrar = ctk.CTkButton(self.main_frame, text="Cerrar Bóveda (Salir)", command=self.destroy, fg_color="#C62828", hover_color="#b71c1c")
            btn_cerrar.pack(side="bottom", pady=10)

            # Primera carga de la lista y del cálculo matemático
            self.actualizar_combinaciones()
            self.refrescar_lista_cuentas()
            self.iniciar_temporizador_inactividad()

    def registrar_actividad(self, event=None):
        """Reinicia el bloqueo mientras la bóveda está abierta."""
        if self.app_core is not None and hasattr(self, "main_frame") and self.main_frame.winfo_exists():
            self.iniciar_temporizador_inactividad()

    def iniciar_temporizador_inactividad(self):
        """Programa el bloqueo de la bóveda tras cinco minutos sin actividad."""
        if self._idle_timer_id is not None:
            self.after_cancel(self._idle_timer_id)
        self._idle_timer_id = self.after(IDLE_TIMEOUT_MS, self.bloquear_por_inactividad)

    def bloquear_por_inactividad(self):
        """Destruye la pantalla y elimina la bóveda descifrada de memoria."""
        self._idle_timer_id = None
        if self.app_core is None:
            return

        if hasattr(self, "main_frame") and self.main_frame.winfo_exists():
            self.main_frame.destroy()
        self.app_core = None
        self.geometry("400x300")
        self.mostrar_pantalla_login()

    def actualizar_combinaciones(self, *args):
        """Aplica el principio de combinatoria en tiempo real basado en las opciones marcadas."""
        longitud = int(self.var_length.get())
        self.lbl_length.configure(text=f"Longitud: {longitud}")

        # Calculamos la base (el número total de caracteres disponibles en la piscina)
        base = 0
        if self.var_upper.get(): base += 26
        if self.var_lower.get(): base += 26
        if self.var_numbers.get(): base += 10
        if self.var_symbols.get(): base += 26

        if base == 0:
            texto = "Selecciona al menos un tipo de carácter."
            color = "red"
        else:
            # Fórmula: Base ^ Longitud
            combinaciones = base ** longitud
            
            texto_num = formatear_combinaciones(combinaciones)
                
            texto = f"Combinaciones posibles: {texto_num}"
            color = "#4CAF50" # Verde

        self.lbl_matematica.configure(text=texto, text_color=color)

    def guardar_nueva_cuenta(self):
        """Captura los datos, valida y envía la orden a main.py."""
        sitio = self.entry_sitio.get()
        usuario = self.entry_usuario.get()
        longitud = int(self.var_length.get())

        if not MIN_PASSWORD_LENGTH <= longitud <= MAX_PASSWORD_LENGTH:
            self.lbl_matematica.configure(
                text=f"Error: la longitud debe estar entre {MIN_PASSWORD_LENGTH} y {MAX_PASSWORD_LENGTH}.",
                text_color="red",
            )
            return

        if not sitio or not usuario:
            self.lbl_matematica.configure(text="Error: Sitio y Usuario son obligatorios.", text_color="red")
            return
            
        if not (self.var_upper.get() or self.var_lower.get() or self.var_numbers.get() or self.var_symbols.get()):
            return # No hace nada si todo está desmarcado

        # Modificamos la función add_account de tu main.py mentalmente para que reciba 
        # las preferencias de los checkboxes, o dejamos que el generador las tome.
        try:
            self.app_core.add_account(sitio, usuario, longitud, self.var_upper.get(), self.var_lower.get(), self.var_numbers.get(), self.var_symbols.get())
            
            # Limpiar entradas
            self.entry_sitio.delete(0, 'end')
            self.entry_usuario.delete(0, 'end')
            
            # Refrescar la lista visual
            self.refrescar_lista_cuentas()
            self.lbl_matematica.configure(text="¡Guardado con éxito!", text_color="#4CAF50")
        except Exception as e:
            self.lbl_matematica.configure(text=f"Error al guardar: {e}", text_color="red")

#-*-*-*-*-*-*-*-*-*-*-*-*-*-Caso Especial Ejercicio 3*-*-*-*-*-*-*-*-*-*-*-*-*-*-*-*-*-*-*-*-*-*

    def guardar_caso_especial(self):
            """Genera y guarda la contraseña con las reglas exactas de combinatoria."""
            sitio = self.entry_sitio.get()
            usuario = self.entry_usuario.get()

            if not sitio or not usuario:
                self.lbl_matematica.configure(text="Error: Sitio y Usuario son obligatorios.", text_color="red")
                return

            # 1. Mostramos la cantidad exacta del ejercicio matemático
            combinaciones_exactas = 1263204800
            texto_num = f"{combinaciones_exactas:,}"
            self.lbl_matematica.configure(text=f"Combinaciones (Ejercicio 3): {texto_num}", text_color="#E67E22")

            try:
                # 2. Generamos la clave con el método nuevo que acabamos de crear
                nueva_clave_especial = self.app_core.generator.generate_ejercicio_3()
                
                # 3. Forzamos el guardado directo en la memoria y en el disco
                # (Usamos la librería uuid que importaste en main.py)
                import uuid
                cuenta_especial = {
                    "id": str(uuid.uuid4()),
                    "site": sitio,
                    "username": usuario,
                    "password": nueva_clave_especial
                }
                self.app_core.vault_data["accounts"].append(cuenta_especial)
                self.app_core._save_vault()
                
                # 4. Limpiamos la interfaz
                self.entry_sitio.delete(0, 'end')
                self.entry_usuario.delete(0, 'end')
                self.refrescar_lista_cuentas()
                
            except Exception as e:
                self.lbl_matematica.configure(text=f"Error al guardar: {e}", text_color="red")

#-*-*-*-*-*-*-*-*-*-*-*-*-*-*-*-*-*-*-*-*-*-*-*-*-*-*-*-*-*-*-*-*-*-*-*-*-*-*-*-*-*-*-*-*-*-*-*-


    def refrescar_lista_cuentas(self):
        """Limpia el contenedor del scroll y vuelve a dibujar las cuentas."""
        # Destruir todo lo que hay en el scroll_frame
        for widget in self.scroll_frame.winfo_children():
            widget.destroy()

        cuentas = self.app_core.vault_data.get("accounts", [])
        termino = self.var_busqueda.get().strip().casefold()
        if termino:
            cuentas = [
                cuenta for cuenta in cuentas
                if termino in cuenta.get("site", "").casefold()
                or termino in cuenta.get("username", "").casefold()
            ]
        
        if not cuentas:
            mensaje = "No hay cuentas que coincidan." if termino else "Tu bóveda está vacía."
            ctk.CTkLabel(self.scroll_frame, text=mensaje, text_color="gray").pack(pady=40)
        else:
            for cuenta in cuentas:
                fila = ctk.CTkFrame(self.scroll_frame)
                fila.pack(fill="x", pady=2, padx=5)
                datos = ctk.CTkFrame(fila, fg_color="transparent")
                datos.pack(side="left", fill="x", expand=True, padx=15, pady=5)
                info_texto = f"🌐 {cuenta['site']}  |  👤 {cuenta['username']}  |  🔑"
                ctk.CTkLabel(datos, text=info_texto, font=("Courier", 13)).pack(side="left")
                password_label = ctk.CTkLabel(datos, text=MASKED_PASSWORD, font=("Courier", 13))
                password_label.pack(side="left", padx=(5, 0))
                ojo = ctk.CTkButton(datos, text="👁️", width=38, command=lambda: None)
                ojo.pack(side="left", padx=(5, 0))
                ojo.bind(
                    "<ButtonPress-1>",
                    lambda event, label=password_label, password=cuenta["password"]: self.revelar_password(label, password),
                )
                ojo.bind(
                    "<ButtonRelease-1>",
                    lambda event, label=password_label: self.ocultar_password(label),
                )

                ctk.CTkButton(
                    fila,
                    text="Copiar",
                    width=70,
                    command=lambda password=cuenta["password"]: self.copiar_al_portapapeles(password),
                ).pack(side="right", padx=(3, 6), pady=5)
                ctk.CTkButton(
                    fila,
                    text="Editar",
                    width=70,
                    command=lambda account=cuenta: self.editar_cuenta(account),
                ).pack(side="right", padx=3, pady=5)
                ctk.CTkButton(
                    fila,
                    text="Borrar",
                    width=70,
                    fg_color="#C62828",
                    hover_color="#b71c1c",
                    command=lambda account_id=cuenta["id"]: self.borrar_cuenta(account_id),
                ).pack(side="right", padx=3, pady=5)

    def revelar_password(self, etiqueta, password: str):
        """Muestra una contraseña solo mientras se mantiene pulsado el ojo."""
        etiqueta.configure(text=password)

    def ocultar_password(self, etiqueta):
        """Vuelve a ocultar una contraseña al soltar el botón del ojo."""
        etiqueta.configure(text=MASKED_PASSWORD)

    def editar_cuenta(self, cuenta: dict):
        """Requests new site and username values and saves the account."""
        nuevo_sitio = ctk.CTkInputDialog(
            text=f"Sitio web:\n(deja el valor actual: {cuenta['site']})",
            title="Editar cuenta",
        ).get_input()
        if nuevo_sitio is None:
            return

        nuevo_usuario = ctk.CTkInputDialog(
            text=f"Usuario o email:\n(deja el valor actual: {cuenta['username']})",
            title="Editar cuenta",
        ).get_input()
        if nuevo_usuario is None:
            return

        nuevo_sitio = nuevo_sitio.strip() or cuenta["site"]
        nuevo_usuario = nuevo_usuario.strip() or cuenta["username"]

        try:
            self.app_core.update_account(cuenta["id"], nuevo_sitio, nuevo_usuario)
            self.refrescar_lista_cuentas()
            self.lbl_matematica.configure(text="Cuenta actualizada.", text_color="#4CAF50")
        except ValueError as error:
            self.lbl_matematica.configure(text=f"Error: {error}", text_color="red")

    def borrar_cuenta(self, account_id: str):
        """Confirms and deletes an account from the vault."""
        confirmar = messagebox.askyesno(
            "Borrar cuenta",
            "¿Seguro que quieres borrar esta cuenta? Esta acción no se puede deshacer.",
            parent=self,
        )
        if not confirmar:
            return

        try:
            self.app_core.delete_account(account_id)
            self.refrescar_lista_cuentas()
            self.lbl_matematica.configure(text="Cuenta borrada.", text_color="#4CAF50")
        except ValueError as error:
            self.lbl_matematica.configure(text=f"Error: {error}", text_color="red")

    def copiar_al_portapapeles(self, texto_a_copiar: str):
        """Copia el texto al portapapeles sin borrarlo automáticamente."""
        self.clipboard_clear()
        self.clipboard_append(texto_a_copiar)
        self.update_idletasks()
        self.lbl_matematica.configure(text="¡Clave copiada!", text_color="#4CAF50")
            
if __name__ == "__main__":
    app = GestorUI()
    app.mainloop()