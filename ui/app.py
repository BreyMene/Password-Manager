import sys
import os
from tkinter import messagebox

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import customtkinter as ctk
from main import PasswordManagerApp

MIN_PASSWORD_LENGTH = 4
MAX_PASSWORD_LENGTH = 30
SCIENTIFIC_NOTATION_LIMIT = 100_000_000_000_000
IDLE_TIMEOUT_MS = 5 * 60 * 1000
MASKED_PASSWORD = "••••••••"

COLORS = {
    "canvas": "#0B1220",
    "sidebar": "#101A2B",
    "panel": "#162338",
    "panel_light": "#1D2D46",
    "border": "#293D5B",
    "text": "#F3F7FC",
    "muted": "#91A4BF",
    "accent": "#35C7B5",
    "accent_hover": "#28A999",
    "danger": "#D85C69",
    "warning": "#E7A95B",
}


def formatear_combinaciones(combinaciones: int) -> str:
    if combinaciones > SCIENTIFIC_NOTATION_LIMIT:
        mantisa, exponente = f"{combinaciones:.2e}".split("e")
        return f"{mantisa.replace('.', ',')} × 10^{int(exponente)}"
    return f"{combinaciones:,}".replace(",", ".")


ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")


class GestorUI(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Vaultline · Gestor de contraseñas")
        self.geometry("1100x720")
        self.minsize(920, 620)
        self.configure(fg_color=COLORS["canvas"])

        self.app_core = None
        self._idle_timer_id = None
        self.idle_timeout_ms = IDLE_TIMEOUT_MS
        self.idle_timeout_minutes = 5
        self.archivo_boveda = "passwords.vault"
        self.es_primera_vez = not os.path.exists(self.archivo_boveda)
        self.bind_all("<Key>", self.registrar_actividad, add="+")
        self.bind_all("<Motion>", self.registrar_actividad, add="+")
        self.bind_all("<Button>", self.registrar_actividad, add="+")
        self.mostrar_pantalla_login()

    def crear_label(self, parent, text, size=13, weight="normal", color=None):
        return ctk.CTkLabel(
            parent,
            text=text,
            text_color=color or COLORS["text"],
            font=("Segoe UI", size, weight),
        )

    def mostrar_pantalla_login(self):
        self.geometry("520x560")
        self.login_frame = ctk.CTkFrame(self, fg_color=COLORS["canvas"])
        self.login_frame.pack(fill="both", expand=True)

        tarjeta = ctk.CTkFrame(self.login_frame, fg_color=COLORS["panel"], corner_radius=18)
        tarjeta.place(relx=0.5, rely=0.5, anchor="center", relwidth=0.82, relheight=0.72)

        marca = self.crear_label(tarjeta, "V", 30, "bold", COLORS["accent"])
        marca.pack(pady=(36, 4))
        self.crear_label(tarjeta, "VAULTLINE", 18, "bold").pack()
        self.crear_label(tarjeta, "Tu bóveda personal, bajo tu control.", 12, color=COLORS["muted"]).pack(pady=(5, 28))

        titulo = "Crea tu bóveda" if self.es_primera_vez else "Desbloquea tu bóveda"
        boton = "Establecer contraseña" if self.es_primera_vez else "Desbloquear bóveda"
        self.crear_label(tarjeta, titulo, 20, "bold").pack(pady=(0, 15))

        self.entry_clave = ctk.CTkEntry(
            tarjeta,
            placeholder_text="Contraseña maestra",
            show="•",
            height=42,
            corner_radius=8,
        )
        self.entry_clave.pack(fill="x", padx=42)
        self.entry_clave.bind("<Return>", lambda _: self.intentar_desbloqueo())
        self.label_error = self.crear_label(tarjeta, "", 12, color=COLORS["danger"])
        self.label_error.pack(pady=(10, 0))
        ctk.CTkButton(
            tarjeta,
            text=boton,
            command=self.intentar_desbloqueo,
            height=42,
            corner_radius=8,
            fg_color=COLORS["accent"],
            hover_color=COLORS["accent_hover"],
            text_color="#07121B",
            font=("Segoe UI", 13, "bold"),
        ).pack(fill="x", padx=42, pady=(20, 12))

    def intentar_desbloqueo(self):
        clave_ingresada = self.entry_clave.get()
        if not clave_ingresada:
            self.label_error.configure(text="Escribe una contraseña para continuar.")
            return
        try:
            self.app_core = PasswordManagerApp(clave_ingresada)
            self.idle_timeout_minutes = int(self.app_core.get_setting("idle_timeout_minutes", 5))
            self.idle_timeout_ms = self.idle_timeout_minutes * 60 * 1000
            self.es_primera_vez = False
            self.login_frame.destroy()
            self.mostrar_pantalla_principal()
        except ValueError as error_personalizado:
            self.label_error.configure(text=str(error_personalizado))
            self.entry_clave.delete(0, "end")
        except Exception:
            self.label_error.configure(text="No se pudo leer la bóveda.")

    def mostrar_pantalla_principal(self):
        self.geometry("1100x720")
        self.main_frame = ctk.CTkFrame(self, fg_color=COLORS["canvas"])
        self.main_frame.pack(fill="both", expand=True)

        self.sidebar = ctk.CTkFrame(self.main_frame, width=230, fg_color=COLORS["sidebar"], corner_radius=0)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)
        self.crear_label(self.sidebar, "V", 32, "bold", COLORS["accent"]).pack(anchor="w", padx=28, pady=(28, 0))
        self.crear_label(self.sidebar, "VAULTLINE", 16, "bold").pack(anchor="w", padx=30, pady=(0, 34))
        self.crear_label(self.sidebar, "ESPACIO DE TRABAJO", 10, "bold", COLORS["muted"]).pack(anchor="w", padx=25, pady=(0, 10))

        self.btn_boveda = self.crear_boton_nav("▦   Bóveda", self.mostrar_vista_boveda)
        self.btn_creador = self.crear_boton_nav("✦   Crear contraseña", self.mostrar_vista_creador)
        self.btn_configuracion = self.crear_boton_nav("⚙   Configuración", self.mostrar_vista_configuracion)
        self.btn_boveda.pack(fill="x", padx=14, pady=3)
        self.btn_creador.pack(fill="x", padx=14, pady=3)
        self.btn_configuracion.pack(fill="x", padx=14, pady=3)
        ctk.CTkFrame(self.sidebar, height=2, fg_color=COLORS["border"]).pack(fill="x", padx=25, pady=28)
        self.crear_label(self.sidebar, "SESIÓN", 10, "bold", COLORS["muted"]).pack(anchor="w", padx=25, pady=(0, 10))
        ctk.CTkButton(self.sidebar, text="↪   Bloquear ahora", command=self.bloquear_por_inactividad, height=38, anchor="w", fg_color="transparent", hover_color=COLORS["panel_light"], text_color=COLORS["muted"]).pack(fill="x", padx=14)
        ctk.CTkButton(self.sidebar, text="×   Salir", command=self.destroy, height=38, anchor="w", fg_color="transparent", hover_color="#42202A", text_color=COLORS["danger"]).pack(fill="x", padx=14, pady=3)
        self.lbl_timeout_sidebar = self.crear_label(self.sidebar, f"Bloqueo automático · {self.idle_timeout_minutes} min", 10, color=COLORS["muted"])
        self.lbl_timeout_sidebar.pack(side="bottom", anchor="w", padx=25, pady=25)

        self.content_frame = ctk.CTkFrame(self.main_frame, fg_color=COLORS["canvas"], corner_radius=0)
        self.content_frame.pack(side="left", fill="both", expand=True, padx=36, pady=28)
        self.mostrar_vista_boveda()
        self.iniciar_temporizador_inactividad()

    def crear_boton_nav(self, texto, comando):
        return ctk.CTkButton(self.sidebar, text=texto, command=comando, height=42, anchor="w", corner_radius=8, fg_color="transparent", hover_color=COLORS["panel_light"], text_color=COLORS["muted"], font=("Segoe UI", 13, "bold"))

    def limpiar_vista(self):
        for widget in self.content_frame.winfo_children():
            widget.destroy()

    def activar_nav(self, activo):
        for boton in (self.btn_boveda, self.btn_creador, self.btn_configuracion):
            boton.configure(fg_color=COLORS["panel_light"] if boton is activo else "transparent", text_color=COLORS["text"] if boton is activo else COLORS["muted"])

    def crear_encabezado(self, etiqueta, titulo, descripcion):
        encabezado = ctk.CTkFrame(self.content_frame, fg_color="transparent")
        encabezado.pack(fill="x", pady=(0, 24))
        self.crear_label(encabezado, etiqueta.upper(), 10, "bold", COLORS["accent"]).pack(anchor="w")
        self.crear_label(encabezado, titulo, 29, "bold").pack(anchor="w", pady=(4, 2))
        self.crear_label(encabezado, descripcion, 13, color=COLORS["muted"]).pack(anchor="w")

    def mostrar_vista_configuracion(self):
        """Shows security and session settings for the unlocked vault."""
        self.limpiar_vista()
        self.activar_nav(self.btn_configuracion)
        self.crear_encabezado("Preferencias", "Configuración", "Ajusta la seguridad de tu sesión y de tu bóveda.")

        contenido = ctk.CTkFrame(self.content_frame, fg_color="transparent")
        contenido.pack(fill="both", expand=True)

        sesion = ctk.CTkFrame(contenido, fg_color=COLORS["panel"], corner_radius=12)
        sesion.pack(fill="x", pady=(0, 14))
        self.crear_label(sesion, "SEGURIDAD DE LA SESIÓN", 10, "bold", COLORS["accent"]).pack(anchor="w", padx=25, pady=(22, 4))
        self.crear_label(sesion, "Bloqueo automático", 15, "bold").pack(anchor="w", padx=25, pady=(12, 2))
        self.crear_label(sesion, "Bloquea la bóveda cuando no haya actividad.", 12, color=COLORS["muted"]).pack(anchor="w", padx=25)
        timeout_row = ctk.CTkFrame(sesion, fg_color="transparent")
        timeout_row.pack(fill="x", padx=25, pady=(14, 22))
        self.timeout_var = ctk.StringVar(value=f"{self.idle_timeout_minutes} minutos")
        ctk.CTkOptionMenu(timeout_row, variable=self.timeout_var, values=["1 minuto", "5 minutos", "10 minutos", "15 minutos", "30 minutos"], width=170, height=36, fg_color=COLORS["panel_light"], button_color=COLORS["accent"], button_hover_color=COLORS["accent_hover"]).pack(side="left")
        ctk.CTkButton(timeout_row, text="Guardar tiempo", command=self.guardar_timeout, width=135, height=36, fg_color=COLORS["accent"], hover_color=COLORS["accent_hover"], text_color="#07121B").pack(side="left", padx=10)

        clave = ctk.CTkFrame(contenido, fg_color=COLORS["panel"], corner_radius=12)
        clave.pack(fill="x")
        self.crear_label(clave, "CONTRASEÑA MAESTRA", 10, "bold", COLORS["accent"]).pack(anchor="w", padx=25, pady=(22, 4))
        self.crear_label(clave, "Cambiar contraseña maestra", 15, "bold").pack(anchor="w", padx=25, pady=(12, 2))
        self.crear_label(clave, "La bóveda se volverá a cifrar con la nueva clave.", 12, color=COLORS["muted"]).pack(anchor="w", padx=25, pady=(0, 12))
        campos_clave = ctk.CTkFrame(clave, fg_color="transparent")
        campos_clave.pack(fill="x", padx=25)
        self.entry_nueva_clave = ctk.CTkEntry(campos_clave, placeholder_text="Nueva contraseña · mínimo 8 caracteres", show="•", height=40, fg_color=COLORS["panel_light"], border_color=COLORS["border"])
        self.entry_nueva_clave.pack(side="left", fill="x", expand=True, padx=(0, 8))
        self.entry_confirmar_clave = ctk.CTkEntry(campos_clave, placeholder_text="Repite la nueva contraseña", show="•", height=40, fg_color=COLORS["panel_light"], border_color=COLORS["border"])
        self.entry_confirmar_clave.pack(side="left", fill="x", expand=True)
        self.lbl_configuracion = self.crear_label(clave, "", 12, color=COLORS["muted"])
        self.lbl_configuracion.pack(anchor="w", padx=25, pady=(10, 0))
        ctk.CTkButton(clave, text="Cambiar contraseña maestra", command=self.cambiar_clave_maestra, height=40, fg_color=COLORS["warning"], hover_color="#C8893E", text_color="#20150A").pack(anchor="w", padx=25, pady=(10, 24))

    def guardar_timeout(self):
        """Saves and applies the selected inactivity timeout."""
        minutos = int(self.timeout_var.get().split()[0])
        self.idle_timeout_minutes = minutos
        self.idle_timeout_ms = minutos * 60 * 1000
        self.app_core.save_setting("idle_timeout_minutes", minutos)
        self.lbl_timeout_sidebar.configure(text=f"Bloqueo automático · {minutos} min")
        self.iniciar_temporizador_inactividad()
        self.lbl_configuracion.configure(text="Tiempo de bloqueo actualizado.", text_color=COLORS["accent"])

    def cambiar_clave_maestra(self):
        """Validates and applies a new master password."""
        nueva = self.entry_nueva_clave.get()
        confirmacion = self.entry_confirmar_clave.get()
        if len(nueva) < 8:
            self.lbl_configuracion.configure(text="La nueva contraseña debe tener al menos 8 caracteres.", text_color=COLORS["danger"])
            return
        if nueva != confirmacion:
            self.lbl_configuracion.configure(text="Las contraseñas no coinciden.", text_color=COLORS["danger"])
            return
        try:
            self.app_core.change_master_password(nueva)
            self.entry_nueva_clave.delete(0, "end")
            self.entry_confirmar_clave.delete(0, "end")
            self.lbl_configuracion.configure(text="Contraseña maestra actualizada correctamente.", text_color=COLORS["accent"])
        except Exception:
            self.lbl_configuracion.configure(text="No se pudo cambiar la contraseña maestra.", text_color=COLORS["danger"])

    def mostrar_vista_boveda(self):
        self.limpiar_vista()
        self.activar_nav(self.btn_boveda)
        self.crear_encabezado("Resumen", "Tu bóveda", "Administra tus accesos guardados desde un solo lugar.")

        cuentas = self.app_core.vault_data.get("accounts", [])
        resumen = ctk.CTkFrame(self.content_frame, fg_color="transparent")
        resumen.pack(fill="x", pady=(0, 20))
        self.crear_label(resumen, f"{len(cuentas)} cuentas guardadas", 13, "bold", COLORS["muted"]).pack(anchor="w")

        barra = ctk.CTkFrame(self.content_frame, fg_color=COLORS["panel"], corner_radius=10)
        barra.pack(fill="x", pady=(0, 12))
        self.var_busqueda = ctk.StringVar()
        self.var_busqueda.trace_add("write", lambda *_: self.refrescar_lista_cuentas())
        ctk.CTkLabel(barra, text="⌕", font=("Segoe UI", 21), text_color=COLORS["muted"]).pack(side="left", padx=(15, 0))
        ctk.CTkEntry(barra, textvariable=self.var_busqueda, placeholder_text="Buscar por sitio o usuario", border_width=0, fg_color="transparent", height=42).pack(side="left", fill="x", expand=True, padx=6)
        ctk.CTkButton(barra, text="＋  Nueva contraseña", command=self.mostrar_vista_creador, width=165, height=34, corner_radius=7, fg_color=COLORS["accent"], hover_color=COLORS["accent_hover"], text_color="#07121B", font=("Segoe UI", 12, "bold")).pack(side="right", padx=7)

        self.scroll_frame = ctk.CTkScrollableFrame(self.content_frame, label_text="Tus cuentas", fg_color="transparent", corner_radius=0)
        self.scroll_frame.pack(fill="both", expand=True)
        self.refrescar_lista_cuentas()

    def mostrar_vista_creador(self):
        self.limpiar_vista()
        self.activar_nav(self.btn_creador)
        self.modo_especial = False
        self.crear_encabezado("Generador", "Crea una contraseña fuerte", "Configura las reglas y guárdala directamente en tu bóveda.")

        cuerpo = ctk.CTkFrame(self.content_frame, fg_color="transparent")
        cuerpo.pack(fill="both", expand=True)
        formulario = ctk.CTkFrame(cuerpo, fg_color=COLORS["panel"], corner_radius=12)
        formulario.pack(side="left", fill="both", expand=True, padx=(0, 12))
        self.crear_label(formulario, "DETALLES DE LA CUENTA", 10, "bold", COLORS["muted"]).pack(anchor="w", padx=25, pady=(25, 18))
        self.crear_label(formulario, "Sitio web", 12, "bold").pack(anchor="w", padx=25, pady=(0, 4))
        self.entry_sitio = ctk.CTkEntry(formulario, placeholder_text="Ej. github.com", height=42, corner_radius=8, border_width=1, border_color=COLORS["border"], fg_color=COLORS["panel_light"])
        self.entry_sitio.pack(fill="x", padx=25, pady=5)
        self.entry_sitio.bind("<Return>", lambda _: self.ejecutar_generacion())
        self.entry_sitio.bind("<KeyRelease>", self.actualizar_estado_generador)
        self.crear_label(formulario, "Usuario o email", 12, "bold").pack(anchor="w", padx=25, pady=(12, 4))
        self.entry_usuario = ctk.CTkEntry(formulario, placeholder_text="Ej. nombre@correo.com", height=42, corner_radius=8, border_width=1, border_color=COLORS["border"], fg_color=COLORS["panel_light"])
        self.entry_usuario.pack(fill="x", padx=25, pady=5)
        self.entry_usuario.bind("<Return>", lambda _: self.ejecutar_generacion())
        self.entry_usuario.bind("<KeyRelease>", self.actualizar_estado_generador)
        self.crear_label(formulario, "TIPOS DE CARACTERES", 10, "bold", COLORS["muted"]).pack(anchor="w", padx=25, pady=(25, 8))
        opciones = ctk.CTkFrame(formulario, fg_color="transparent")
        opciones.pack(fill="x", padx=20)
        self.var_upper = ctk.BooleanVar(value=True)
        self.var_lower = ctk.BooleanVar(value=True)
        self.var_numbers = ctk.BooleanVar(value=True)
        self.var_symbols = ctk.BooleanVar(value=True)
        self.controles_generador = []
        for indice, (texto, variable) in enumerate((("Mayúsculas", self.var_upper), ("Minúsculas", self.var_lower), ("Números", self.var_numbers), ("Símbolos", self.var_symbols))):
            control = ctk.CTkCheckBox(opciones, text=texto, variable=variable, command=self.actualizar_combinaciones)
            control.grid(row=indice // 2, column=indice % 2, sticky="w", padx=5, pady=5)
            self.controles_generador.append(control)
        opciones.columnconfigure(0, weight=1)
        opciones.columnconfigure(1, weight=1)
        self.crear_label(formulario, "LONGITUD", 10, "bold", COLORS["muted"]).pack(anchor="w", padx=25, pady=(22, 4))
        self.var_length = ctk.IntVar(value=16)
        self.lbl_length = self.crear_label(formulario, "16 caracteres", 13, "bold", COLORS["accent"])
        self.lbl_length.pack(anchor="e", padx=25)
        self.slider_length = ctk.CTkSlider(formulario, from_=MIN_PASSWORD_LENGTH, to=MAX_PASSWORD_LENGTH, variable=self.var_length, command=self.actualizar_combinaciones, progress_color=COLORS["accent"], button_color=COLORS["accent"], button_hover_color=COLORS["accent_hover"])
        self.slider_length.pack(fill="x", padx=25, pady=(5, 22))
        self.lbl_matematica = self.crear_label(formulario, "Completa los datos para continuar. ", 12, color=COLORS["muted"])
        self.lbl_matematica.pack(anchor="w", padx=25, pady=(0, 20))
        ayuda = ctk.CTkFrame(cuerpo, width=245, fg_color=COLORS["panel_light"], corner_radius=12)
        ayuda.pack(side="right", fill="y")
        ayuda.pack_propagate(False)
        self.crear_label(ayuda, "ACCIÓN", 10, "bold", COLORS["accent"]).pack(anchor="w", padx=22, pady=(25, 12))
        self.btn_guardar = ctk.CTkButton(ayuda, text="Crear contraseña", command=self.ejecutar_generacion, height=42, corner_radius=8, fg_color=COLORS["accent"], hover_color=COLORS["accent_hover"], text_color="#07121B", font=("Segoe UI", 13, "bold"))
        self.btn_guardar.pack(fill="x", padx=22, pady=(0, 18))
        self.crear_label(ayuda, "COMBINACIONES POSIBLES", 10, "bold", COLORS["muted"]).pack(anchor="w", padx=22, pady=(0, 5))
        self.lbl_combinaciones_panel = ctk.CTkLabel(ayuda, text="Calculando...", text_color=COLORS["accent"], font=("Segoe UI", 16, "bold"), wraplength=195, justify="left")
        self.lbl_combinaciones_panel.pack(anchor="w", padx=22, pady=(0, 8))
        self.lbl_formula_ejercicio_3 = ctk.CTkLabel(ayuda, text="", text_color=COLORS["muted"], font=("Segoe UI", 11), wraplength=195, justify="left")
        self.lbl_formula_ejercicio_3.pack(anchor="w", padx=22, pady=(0, 18))
        ctk.CTkFrame(ayuda, height=1, fg_color=COLORS["border"]).pack(fill="x", padx=22, pady=(0, 18))
        self.crear_label(ayuda, "EJERCICIO 3", 10, "bold", COLORS["warning"]).pack(anchor="w", padx=22, pady=(0, 10))
        ctk.CTkLabel(ayuda, text="Genera una clave especial de 6 caracteres con una letra inicial y al menos un número.", text_color=COLORS["text"], font=("Segoe UI", 13), wraplength=195, justify="left").pack(anchor="w", padx=22, pady=5, fill="x")
        ctk.CTkLabel(ayuda, text="Al activarlo se bloquean las reglas normales, pero puedes volver cuando quieras.", text_color=COLORS["muted"], font=("Segoe UI", 12), wraplength=195, justify="left").pack(anchor="w", padx=22, pady=(14, 22), fill="x")
        self.btn_especial = ctk.CTkButton(ayuda, text="Activar Ejercicio 3", command=self.activar_modo_especial, height=42, corner_radius=8, fg_color=COLORS["warning"], hover_color="#C8893E", text_color="#20150A", font=("Segoe UI", 12, "bold"))
        self.btn_especial.pack(fill="x", padx=22, pady=(0, 22))
        ctk.CTkFrame(ayuda, height=1, fg_color=COLORS["border"]).pack(fill="x", padx=22, pady=8)
        self.actualizar_combinaciones()
        self.actualizar_estado_generador()

    def obtener_total_ejercicio_3(self):
        """Devuelve el total exacto de combinaciones válidas para el Ejercicio 3."""
        if self.app_core is not None:
            try:
                return self.app_core.generator.contar_combinaciones_ejercicio_3()
            except Exception:
                pass
        return 26 * (36 ** 5 - 26 ** 5)

    def activar_modo_especial(self):
        """Activa el modo del ejercicio 3 y bloquea las opciones normales."""
        self.modo_especial = True
        for control in self.controles_generador:
            control.configure(state="disabled")
        self.slider_length.configure(state="disabled")
        self.btn_guardar.configure(state="normal", text="Crear contraseña · Ejercicio 3")
        self.btn_especial.configure(
            text="Volver al modo normal",
            command=self.desactivar_modo_especial,
            fg_color=COLORS["panel_light"],
            hover_color=COLORS["border"],
            text_color=COLORS["text"],
        )
        self.lbl_matematica.configure(
            text="Modo Ejercicio 3 activo. Completa sitio y usuario para guardar.",
            text_color=COLORS["warning"],
        )
        total_ejercicio_3 = self.obtener_total_ejercicio_3()
        self.lbl_combinaciones_panel.configure(text=formatear_combinaciones(total_ejercicio_3), text_color=COLORS["warning"])
        self.lbl_formula_ejercicio_3.configure(
            text=f"26 × (36^5 − 26^5) = {formatear_combinaciones(total_ejercicio_3)}",
            text_color=COLORS["warning"],
        )
        self.actualizar_estado_generador()

    def ejecutar_generacion(self):
        """Ejecuta la acción correspondiente al modo actual del generador."""
        if self.modo_especial:
            self.guardar_caso_especial()
        else:
            self.guardar_nueva_cuenta()

    def desactivar_modo_especial(self):
        """Restaura los controles normales del generador."""
        self.modo_especial = False
        for control in self.controles_generador:
            control.configure(state="normal")
        self.slider_length.configure(state="normal")
        self.btn_guardar.configure(state="normal", text="Crear contraseña")
        self.btn_especial.configure(
            text="Activar Ejercicio 3",
            command=self.activar_modo_especial,
            fg_color=COLORS["warning"],
            hover_color="#C8893E",
            text_color="#20150A",
        )
        self.lbl_formula_ejercicio_3.configure(text="")
        self.actualizar_combinaciones()
        self.actualizar_estado_generador()

    def registrar_actividad(self, event=None):
        """Reinicia el bloqueo mientras la bóveda está abierta."""
        if self.app_core is not None and hasattr(self, "main_frame") and self.main_frame.winfo_exists():
            self.iniciar_temporizador_inactividad()

    def iniciar_temporizador_inactividad(self):
        """Programa el bloqueo de la bóveda tras cinco minutos sin actividad."""
        if self._idle_timer_id is not None:
            self.after_cancel(self._idle_timer_id)
        self._idle_timer_id = self.after(self.idle_timeout_ms, self.bloquear_por_inactividad)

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

        texto_num = "Sin combinaciones"
        if base == 0:
            texto = "Selecciona al menos un tipo de carácter."
            color = "red"
        else:
            # Fórmula: Base ^ Longitud
            combinaciones = base ** longitud
            
            texto_num = formatear_combinaciones(combinaciones)
                
            texto = f"Combinaciones posibles: {texto_num}"
            color = "#4CAF50" # Verde

        if hasattr(self, "lbl_combinaciones_panel"):
            if not getattr(self, "modo_especial", False):
                self.lbl_combinaciones_panel.configure(text=texto_num, text_color=color)
        if hasattr(self, "btn_guardar"):
            self.actualizar_estado_generador()

    def actualizar_estado_generador(self, event=None):
        """Activa el botón solo cuando la cuenta tiene los datos mínimos."""
        sitio_valido = bool(self.entry_sitio.get().strip())
        usuario_valido = bool(self.entry_usuario.get().strip())
        configuracion_valida = self.modo_especial or any((
            self.var_upper.get(),
            self.var_lower.get(),
            self.var_numbers.get(),
            self.var_symbols.get(),
        ))
        habilitado = sitio_valido and usuario_valido and configuracion_valida
        self.btn_guardar.configure(state="normal" if habilitado else "disabled")

    def mostrar_error_generador(self, mensaje, campos=()):
        """Muestra una validación comprensible y marca los campos afectados."""
        self.lbl_matematica.configure(text=mensaje, text_color=COLORS["danger"])
        for nombre, campo in (("sitio", self.entry_sitio), ("usuario", self.entry_usuario)):
            campo.configure(border_color=COLORS["danger"] if nombre in campos else COLORS["border"])

    def guardar_nueva_cuenta(self):
        """Captura los datos, valida y envía la orden a main.py."""
        sitio = self.entry_sitio.get()
        usuario = self.entry_usuario.get()
        longitud = int(self.var_length.get())

        if not MIN_PASSWORD_LENGTH <= longitud <= MAX_PASSWORD_LENGTH:
            self.mostrar_error_generador(f"La longitud debe estar entre {MIN_PASSWORD_LENGTH} y {MAX_PASSWORD_LENGTH}.")
            return

        if not sitio and not usuario:
            self.mostrar_error_generador("Escribe el sitio web y el usuario para continuar.", ("sitio", "usuario"))
            return
        if not sitio:
            self.mostrar_error_generador("El sitio web es necesario para guardar la cuenta.", ("sitio",))
            return
        if not usuario:
            self.mostrar_error_generador("El usuario o email es necesario para guardar la cuenta.", ("usuario",))
            return
            
        if not (self.var_upper.get() or self.var_lower.get() or self.var_numbers.get() or self.var_symbols.get()):
            self.mostrar_error_generador("Selecciona al menos un tipo de carácter.")
            return # No hace nada si todo está desmarcado

        # Modificamos la función add_account de tu main.py mentalmente para que reciba 
        # las preferencias de los checkboxes, o dejamos que el generador las tome.
        try:
            self.app_core.add_account(sitio, usuario, longitud, self.var_upper.get(), self.var_lower.get(), self.var_numbers.get(), self.var_symbols.get())
            
            # Limpiar entradas
            self.entry_sitio.delete(0, 'end')
            self.entry_usuario.delete(0, 'end')
            
            self.mostrar_vista_boveda()
        except Exception as e:
            self.mostrar_error_generador("No se pudo guardar la contraseña. Revisa los datos e inténtalo de nuevo.")

#-*-*-*-*-*-*-*-*-*-*-*-*-*-Caso Especial Ejercicio 3*-*-*-*-*-*-*-*-*-*-*-*-*-*-*-*-*-*-*-*-*-*

    def guardar_caso_especial(self):
            """Genera y guarda la contraseña con las reglas exactas de combinatoria."""
            sitio = self.entry_sitio.get()
            usuario = self.entry_usuario.get()

            if not sitio or not usuario:
                campos = tuple(nombre for nombre, valor in (("sitio", sitio), ("usuario", usuario)) if not valor)
                self.mostrar_error_generador("Completa el sitio web y el usuario para guardar el Ejercicio 3.", campos)
                return

            self.lbl_matematica.configure(text="Generando la contraseña del Ejercicio 3...", text_color=COLORS["warning"])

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
                self.desactivar_modo_especial()
                self.mostrar_vista_boveda()
                
            except Exception as e:
                self.mostrar_error_generador("No se pudo guardar la contraseña especial. Inténtalo de nuevo.")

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
                fila = ctk.CTkFrame(self.scroll_frame, fg_color=COLORS["panel"], corner_radius=10)
                fila.pack(fill="x", pady=5, padx=2)
                datos = ctk.CTkFrame(fila, fg_color="transparent")
                datos.pack(side="left", fill="x", expand=True, padx=18, pady=13)
                self.crear_label(datos, cuenta["site"], 14, "bold").pack(anchor="w")
                self.crear_label(datos, cuenta["username"], 11, color=COLORS["muted"]).pack(anchor="w", pady=(3, 0))
                password_row = ctk.CTkFrame(datos, fg_color="transparent")
                password_row.pack(anchor="w", pady=(8, 0))
                self.crear_label(password_row, "CONTRASEÑA", 9, "bold", COLORS["muted"]).pack(side="left", padx=(0, 9))
                password_label = self.crear_label(password_row, MASKED_PASSWORD, 12, "bold", COLORS["accent"])
                password_label.pack(side="left")
                ojo = ctk.CTkButton(password_row, text="👁", width=32, height=26, corner_radius=6, fg_color=COLORS["panel_light"], hover_color=COLORS["border"], command=lambda: None)
                ojo.pack(side="left", padx=(7, 0))
                ojo.bind(
                    "<ButtonPress-1>",
                    lambda event, label=password_label, password=cuenta["password"]: self.revelar_password(label, password),
                )
                ojo.bind(
                    "<ButtonRelease-1>",
                    lambda event, label=password_label: self.ocultar_password(label),
                )

                acciones = ctk.CTkFrame(fila, fg_color="transparent")
                acciones.pack(side="right", padx=12, pady=12)
                ctk.CTkButton(
                    acciones,
                    text="Copiar",
                    width=78,
                    height=32,
                    corner_radius=6,
                    fg_color=COLORS["accent"],
                    hover_color=COLORS["accent_hover"],
                    text_color="#07121B",
                    command=lambda password=cuenta["password"]: self.copiar_al_portapapeles(password),
                ).pack(side="left", padx=3)
                ctk.CTkButton(
                    acciones,
                    text="Editar",
                    width=70,
                    height=32,
                    corner_radius=6,
                    fg_color=COLORS["panel_light"],
                    hover_color=COLORS["border"],
                    command=lambda account=cuenta: self.editar_cuenta(account),
                ).pack(side="left", padx=3)
                ctk.CTkButton(
                    acciones,
                    text="Borrar",
                    width=70,
                    height=32,
                    corner_radius=6,
                    fg_color=COLORS["danger"],
                    hover_color="#B94756",
                    command=lambda account_id=cuenta["id"]: self.borrar_cuenta(account_id),
                ).pack(side="left", padx=3)

    def revelar_password(self, etiqueta, password: str):
        """Muestra una contraseña solo mientras se mantiene pulsado el ojo."""
        etiqueta.configure(text=password)

    def ocultar_password(self, etiqueta):
        """Vuelve a ocultar una contraseña al soltar el botón del ojo."""
        etiqueta.configure(text=MASKED_PASSWORD)

    def editar_cuenta(self, cuenta: dict):
        """Opens the full-page account editor."""
        self.limpiar_vista()
        self.activar_nav(self.btn_boveda)
        self.crear_encabezado("Cuenta", "Editar acceso", "Actualiza los datos de esta cuenta desde una vista segura.")

        editor = ctk.CTkFrame(self.content_frame, fg_color=COLORS["panel"], corner_radius=12)
        editor.pack(fill="x", padx=8, pady=4)
        self.crear_label(editor, "DATOS DE LA CUENTA", 10, "bold", COLORS["accent"]).pack(anchor="w", padx=28, pady=(26, 18))

        self.crear_label(editor, "Sitio web", 12, "bold").pack(anchor="w", padx=28, pady=(0, 4))
        self.edit_site = ctk.CTkEntry(editor, height=42, corner_radius=8, fg_color=COLORS["panel_light"], border_color=COLORS["border"])
        self.edit_site.insert(0, cuenta["site"])
        self.edit_site.pack(fill="x", padx=28, pady=(0, 16))

        self.crear_label(editor, "Usuario o email", 12, "bold").pack(anchor="w", padx=28, pady=(0, 4))
        self.edit_username = ctk.CTkEntry(editor, height=42, corner_radius=8, fg_color=COLORS["panel_light"], border_color=COLORS["border"])
        self.edit_username.insert(0, cuenta["username"])
        self.edit_username.pack(fill="x", padx=28, pady=(0, 16))

        self.crear_label(editor, "Contraseña", 12, "bold").pack(anchor="w", padx=28, pady=(0, 4))
        password_row = ctk.CTkFrame(editor, fg_color="transparent")
        password_row.pack(fill="x", padx=28, pady=(0, 8))
        self.edit_password = ctk.CTkEntry(password_row, height=42, corner_radius=8, fg_color=COLORS["panel_light"], border_color=COLORS["border"], show="•")
        self.edit_password.insert(0, cuenta["password"])
        self.edit_password.pack(side="left", fill="x", expand=True)
        self.edit_password_visible = False
        ctk.CTkButton(password_row, text="👁", width=42, height=42, command=self.alternar_password_edicion, fg_color=COLORS["panel_light"], hover_color=COLORS["border"]).pack(side="left", padx=(8, 0))

        aviso = ctk.CTkFrame(editor, fg_color="#2A2115", corner_radius=8)
        aviso.pack(fill="x", padx=28, pady=(10, 22))
        self.crear_label(aviso, "Aviso de seguridad", 12, "bold", COLORS["warning"]).pack(anchor="w", padx=14, pady=(12, 3))
        ctk.CTkLabel(aviso, text="Cambiar la contraseña actualizará la credencial guardada. Asegúrate de conocer la nueva contraseña antes de guardar.", text_color="#E8D5B7", font=("Segoe UI", 12), wraplength=700, justify="left").pack(anchor="w", padx=14, pady=(0, 12))

        self.lbl_edicion = self.crear_label(editor, "", 12, color=COLORS["danger"])
        self.lbl_edicion.pack(anchor="w", padx=28, pady=(0, 8))
        acciones = ctk.CTkFrame(editor, fg_color="transparent")
        acciones.pack(fill="x", padx=28, pady=(0, 26))
        ctk.CTkButton(acciones, text="Guardar cambios", command=lambda: self.guardar_edicion_cuenta(cuenta), height=42, width=160, fg_color=COLORS["accent"], hover_color=COLORS["accent_hover"], text_color="#07121B").pack(side="left")
        ctk.CTkButton(acciones, text="Cancelar", command=self.mostrar_vista_boveda, height=42, width=110, fg_color=COLORS["panel_light"], hover_color=COLORS["border"]).pack(side="left", padx=10)

    def alternar_password_edicion(self):
        """Toggles password visibility only inside the editor."""
        self.edit_password_visible = not self.edit_password_visible
        self.edit_password.configure(show="" if self.edit_password_visible else "•")

    def guardar_edicion_cuenta(self, cuenta: dict):
        """Validates and persists all edited account fields."""
        sitio = self.edit_site.get().strip()
        usuario = self.edit_username.get().strip()
        password = self.edit_password.get()
        if not sitio or not usuario or not password:
            self.lbl_edicion.configure(text="Completa el sitio, usuario y contraseña antes de guardar.")
            return
        try:
            self.app_core.update_account(cuenta["id"], sitio, usuario, password)
            self.mostrar_vista_boveda()
        except ValueError as error:
            self.lbl_edicion.configure(text=str(error))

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
            self.mostrar_vista_boveda()
        except ValueError as error:
            self.title(f"Vaultline · Error: {error}")

    def copiar_al_portapapeles(self, texto_a_copiar: str):
        """Copia el texto al portapapeles sin borrarlo automáticamente."""
        self.clipboard_clear()
        self.clipboard_append(texto_a_copiar)
        self.update_idletasks()
        titulo_anterior = self.title()
        self.title("Vaultline · Contraseña copiada")
        self.after(1800, lambda: self.title(titulo_anterior) if self.winfo_exists() else None)
            
if __name__ == "__main__":
    app = GestorUI()
    app.mainloop()