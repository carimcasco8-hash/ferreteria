import customtkinter as ctk
from database.database import Database

class LoginWindow:
    def __init__(self, parent, app):
        self.parent = parent
        self.app = app
        self.db = Database()

        # Crear widgets
        self.frame = ctk.CTkFrame(self.parent, corner_radius=15)
        self.frame.pack(pady=50, padx=50, fill="both", expand=True)

        # Título
        titulo = ctk.CTkLabel(self.frame, text="Iniciar Sesión", font=("Arial", 28, "bold"))
        titulo.pack(pady=(30, 20))

        # Usuario
        ctk.CTkLabel(self.frame, text="Usuario:", font=("Arial", 14)).pack(anchor="w", padx=50)
        self.usuario_entry = ctk.CTkEntry(self.frame, placeholder_text="Ingrese usuario", width=300)
        self.usuario_entry.pack(pady=(5, 15), padx=50)
        self.usuario_entry.focus()

        # Contraseña
        ctk.CTkLabel(self.frame, text="Contraseña:", font=("Arial", 14)).pack(anchor="w", padx=50)
        self.password_entry = ctk.CTkEntry(self.frame, placeholder_text="Ingrese contraseña", show="*", width=300)
        self.password_entry.pack(pady=(5, 5), padx=50)

        # Checkbox mostrar contraseña
        self.show_pass_var = ctk.IntVar(value=0)
        self.show_pass_check = ctk.CTkCheckBox(self.frame, text="Mostrar contraseña", variable=self.show_pass_var,
                                               command=self.toggle_password)
        self.show_pass_check.pack(anchor="w", padx=50, pady=(5, 15))

        # Botón Ingresar
        self.btn_ingresar = ctk.CTkButton(self.frame, text="Ingresar", width=200, height=40,
                                          command=self.validar_login)
        self.btn_ingresar.pack(pady=(10, 20))

        # Label de error
        self.error_label = ctk.CTkLabel(self.frame, text="", text_color="red", font=("Arial", 12))
        self.error_label.pack(pady=(0, 10))

        # Asociar Enter al botón
        self.parent.bind("<Return>", lambda e: self.validar_login())

        # Cargar último usuario si existe (opcional)
        # self.cargar_ultimo_usuario()

    def toggle_password(self):
        if self.show_pass_var.get():
            self.password_entry.configure(show="")
        else:
            self.password_entry.configure(show="*")

    def validar_login(self):
        usuario = self.usuario_entry.get().strip()
        password = self.password_entry.get().strip()

        if not usuario or not password:
            self.error_label.configure(text="Complete todos los campos")
            return

        user_data = self.db.verificar_credenciales(usuario, password)
        if user_data:
            # Guardar último usuario (podemos usar un archivo o variable)
            self.error_label.configure(text="")
            # Limpiar frame y llamar a la caja
            self.app.show_caja(dict(user_data))  # Convertir Row a dict
        else:
            self.error_label.configure(text="Usuario o contraseña incorrectos")
            self.password_entry.delete(0, "end")
            self.password_entry.focus()