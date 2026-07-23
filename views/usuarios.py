import customtkinter as ctk
from tkinter import messagebox
import json
from database.database import Database

class UsuariosWindow:
    def __init__(self, parent, app, usuario):
        self.parent = parent
        self.app = app
        self.usuario = usuario
        self.db = Database()
        self.usuarios = []

        self.frame = ctk.CTkFrame(self.parent, corner_radius=10)
        self.frame.pack(fill="both", expand=True, padx=10, pady=10)

        self._crear_barra_superior()
        self._crear_panel_filtros()
        self._crear_tabla_usuarios()
        self.cargar_usuarios()

    def _crear_barra_superior(self):
        barra = ctk.CTkFrame(self.frame, height=40, corner_radius=5)
        barra.pack(fill="x", padx=10, pady=(10, 5))

        titulo = ctk.CTkLabel(barra, text="Gestión de Usuarios", font=("Arial", 18, "bold"))
        titulo.pack(side="left", padx=10)

        self._btn_navegacion(barra, "📦 Productos", self.ir_productos)
        self._btn_navegacion(barra, "🧾 Ventas", self.ir_ventas)
        self._btn_navegacion(barra, "📈 Dashboard", self.ir_dashboard)
        self._btn_navegacion(barra, "⚙️ Config", self.ir_configuracion)

        btn_volver = ctk.CTkButton(barra, text="⬅ Volver a Caja", command=self.volver_caja, width=120)
        btn_volver.pack(side="right", padx=5)

        if self.usuario.get('rol') == 'Administrador':
            btn_agregar = ctk.CTkButton(barra, text="➕ Agregar Usuario", command=self.abrir_formulario_agregar, width=160)
            btn_agregar.pack(side="right", padx=5)

    def _btn_navegacion(self, parent, texto, comando):
        btn = ctk.CTkButton(parent, text=texto, command=comando, width=90)
        btn.pack(side="left", padx=2)

    def ir_productos(self):
        from views.productos import ProductosWindow
        for widget in self.parent.winfo_children():
            widget.destroy()
        ProductosWindow(self.parent, self.app, self.usuario)

    def ir_ventas(self):
        from views.ventas import VentasWindow
        for widget in self.parent.winfo_children():
            widget.destroy()
        VentasWindow(self.parent, self.app, self.usuario)

    def ir_dashboard(self):
        from views.dashboard import DashboardWindow
        for widget in self.parent.winfo_children():
            widget.destroy()
        DashboardWindow(self.parent, self.app, self.usuario)

    def ir_configuracion(self):
        from views.configuracion import ConfiguracionWindow
        for widget in self.parent.winfo_children():
            widget.destroy()
        ConfiguracionWindow(self.parent, self.app, self.usuario)

    def _crear_panel_filtros(self):
        frame_filtros = ctk.CTkFrame(self.frame)
        frame_filtros.pack(fill="x", padx=10, pady=10)

        ctk.CTkLabel(frame_filtros, text="Buscar usuario:", font=("Arial", 14)).pack(side="left", padx=5)
        self.search_var = ctk.StringVar()
        entry_search = ctk.CTkEntry(frame_filtros, textvariable=self.search_var, placeholder_text="Nombre o usuario", width=220)
        entry_search.pack(side="left", padx=5)

        btn_buscar = ctk.CTkButton(frame_filtros, text="🔍 Buscar", command=self.cargar_usuarios, width=90)
        btn_buscar.pack(side="left", padx=5)

        btn_limpiar = ctk.CTkButton(frame_filtros, text="🔄 Limpiar", command=self._limpiar_filtro, width=90)
        btn_limpiar.pack(side="left", padx=5)

        entry_search.bind("<Return>", lambda e: self.cargar_usuarios())

    def _crear_tabla_usuarios(self):
        frame_tabla = ctk.CTkFrame(self.frame)
        frame_tabla.pack(fill="both", expand=True, padx=10, pady=10)

        headers = ["ID", "Nombre", "Usuario", "Rol", "Activo", "Acciones"]
        for i, header in enumerate(headers):
            label = ctk.CTkLabel(frame_tabla, text=header, font=("Arial", 12, "bold"))
            label.grid(row=0, column=i, padx=5, pady=5, sticky="w")
            if i == len(headers) - 1:
                label.grid_configure(sticky="e")

        self.scrollable_frame = ctk.CTkScrollableFrame(frame_tabla)
        self.scrollable_frame.grid(row=1, column=0, columnspan=len(headers), sticky="nsew", pady=5)

        for i in range(len(headers)):
            frame_tabla.grid_columnconfigure(i, weight=1)
        frame_tabla.grid_rowconfigure(1, weight=1)

    def cargar_usuarios(self):
        for widget in self.scrollable_frame.winfo_children():
            widget.destroy()

        filtro = self.search_var.get().strip()
        self.usuarios = self.db.listar_usuarios(filtro if filtro else None)

        if not self.usuarios:
            label = ctk.CTkLabel(self.scrollable_frame, text="No se encontraron usuarios", font=("Arial", 14))
            label.pack(pady=20)
            return

        for index, usuario in enumerate(self.usuarios):
            self._agregar_fila_usuario(index, usuario)

    def _agregar_fila_usuario(self, index, usuario):
        label_id = ctk.CTkLabel(self.scrollable_frame, text=str(usuario['id']))
        label_id.grid(row=index, column=0, padx=5, pady=2, sticky="w")

        label_nombre = ctk.CTkLabel(self.scrollable_frame, text=usuario['nombre'])
        label_nombre.grid(row=index, column=1, padx=5, pady=2, sticky="w")

        label_usuario = ctk.CTkLabel(self.scrollable_frame, text=usuario['usuario'])
        label_usuario.grid(row=index, column=2, padx=5, pady=2, sticky="w")

        label_rol = ctk.CTkLabel(self.scrollable_frame, text=usuario['rol'])
        label_rol.grid(row=index, column=3, padx=5, pady=2, sticky="w")

        label_activo = ctk.CTkLabel(self.scrollable_frame, text="Sí" if usuario['activo'] else "No")
        label_activo.grid(row=index, column=4, padx=5, pady=2, sticky="w")

        acciones = ctk.CTkFrame(self.scrollable_frame)
        acciones.grid(row=index, column=5, padx=5, pady=2)

        btn_editar = ctk.CTkButton(acciones, text="✏️", width=30, command=lambda u=usuario: self.abrir_formulario_editar(u))
        btn_editar.pack(side="left", padx=2)

        if usuario['id'] != self.usuario['id']:
            btn_eliminar = ctk.CTkButton(acciones, text="🗑️", width=30, fg_color="red", hover_color="#8B0000",
                                        command=lambda u=usuario: self.eliminar_usuario(u))
            btn_eliminar.pack(side="left", padx=2)

    def abrir_formulario_agregar(self):
        self._abrir_formulario()

    def abrir_formulario_editar(self, usuario):
        self._abrir_formulario(usuario)

    def _abrir_formulario(self, usuario=None):
        ventana = ctk.CTkToplevel(self.app)
        ventana.title("Agregar Usuario" if usuario is None else "Editar Usuario")
        ventana.geometry("480x520")
        ventana.transient(self.app)
        ventana.grab_set()

        scroll_frame = ctk.CTkScrollableFrame(ventana)
        scroll_frame.pack(fill="both", expand=True, padx=10, pady=10)

        ctk.CTkLabel(scroll_frame, text="Nombre:", font=("Arial", 12)).pack(anchor="w", padx=20, pady=(20, 5))
        nombre_entry = ctk.CTkEntry(scroll_frame, width=360)
        nombre_entry.pack(padx=20)

        ctk.CTkLabel(scroll_frame, text="Usuario:", font=("Arial", 12)).pack(anchor="w", padx=20, pady=(15, 5))
        usuario_entry = ctk.CTkEntry(scroll_frame, width=360)
        usuario_entry.pack(padx=20)

        ctk.CTkLabel(scroll_frame, text="Rol:", font=("Arial", 12)).pack(anchor="w", padx=20, pady=(15, 5))
        rol_var = ctk.StringVar(value="Empleado")
        rol_menu = ctk.CTkOptionMenu(scroll_frame, values=["Administrador", "Empleado"], variable=rol_var)
        rol_menu.pack(padx=20)

        ctk.CTkLabel(scroll_frame, text="Activo:", font=("Arial", 12)).pack(anchor="w", padx=20, pady=(15, 5))
        activo_var = ctk.IntVar(value=1)
        activo_check = ctk.CTkCheckBox(scroll_frame, text="Usuario activo", variable=activo_var)
        activo_check.pack(padx=20)

        ctk.CTkLabel(scroll_frame, text="Contraseña:", font=("Arial", 12)).pack(anchor="w", padx=20, pady=(15, 5))
        password_entry = ctk.CTkEntry(scroll_frame, show="*", width=360)
        password_entry.pack(padx=20)

        ctk.CTkLabel(scroll_frame, text="Permisos:", font=("Arial", 12)).pack(anchor="w", padx=20, pady=(15, 5))
        permisos_frame = ctk.CTkFrame(scroll_frame)
        permisos_frame.pack(fill="x", padx=20)

        permisos_opciones = [
            ("Gestionar productos", "gestionar_productos"),
            ("Gestionar stock", "gestionar_stock"),
            ("Gestionar ventas", "gestionar_ventas"),
            ("Gestionar usuarios", "gestionar_usuarios"),
            ("Gestionar configuracion", "gestionar_configuracion"),
            ("Ver dashboard", "ver_dashboard")
        ]
        permiso_vars = {}
        for texto, valor in permisos_opciones:
            var = ctk.IntVar(value=0)
            checkbox = ctk.CTkCheckBox(permisos_frame, text=texto, variable=var)
            checkbox.pack(anchor="w", pady=2)
            permiso_vars[valor] = var

        if usuario:
            nombre_entry.insert(0, usuario['nombre'])
            usuario_entry.insert(0, usuario['usuario'])
            usuario_entry.configure(state="disabled")
            rol_var.set(usuario['rol'])
            activo_var.set(usuario['activo'])
            permisos_actuales = json.loads(usuario['permisos'] or '[]')
            for valor, var in permiso_vars.items():
                var.set(1 if valor in permisos_actuales else 0)

        def guardar():
            nombre = nombre_entry.get().strip()
            username = usuario_entry.get().strip()
            rol = rol_var.get()
            activo = activo_var.get()
            password = password_entry.get().strip()
            permisos_seleccionados = [perm for perm, var in permiso_vars.items() if var.get() == 1]

            if not nombre or not username:
                messagebox.showwarning("Advertencia", "Ingrese nombre y usuario")
                return
            if usuario is None and not password:
                messagebox.showwarning("Advertencia", "Ingrese una contraseña")
                return
            if password and len(password) < 6:
                messagebox.showwarning("Advertencia", "La contraseña debe tener al menos 6 caracteres")
                return

            try:
                if usuario is None:
                    self.db.crear_usuario(nombre, username, password, rol, activo, permisos_seleccionados)
                else:
                    self.db.actualizar_usuario(usuario['id'], nombre, username, rol, activo, permisos_seleccionados)
                    if password:
                        self.db.cambiar_password(usuario['id'], password)
                messagebox.showinfo("Éxito", "Usuario guardado correctamente")
                ventana.destroy()
                self.cargar_usuarios()
            except Exception as e:
                messagebox.showerror("Error", f"No se pudo guardar el usuario: {e}")

        btn_guardar = ctk.CTkButton(scroll_frame, text="Guardar", width=140, command=guardar)
        btn_guardar.pack(pady=20)

        ventana.bind("<Return>", lambda e: guardar())

    def eliminar_usuario(self, usuario):
        if usuario['rol'] == 'Administrador':
            count = self.db.execute_query("SELECT COUNT(*) as total FROM usuarios WHERE rol = 'Administrador'")
            if count and count[0]['total'] <= 1:
                messagebox.showerror("Error", "No se puede eliminar el ultimo Administrador del sistema")
                return
        if not messagebox.askyesno("Confirmar", f"¿Eliminar al usuario {usuario['nombre']}?"):
            return
        try:
            self.db.eliminar_usuario(usuario['id'])
            messagebox.showinfo("Éxito", "Usuario eliminado correctamente")
            self.cargar_usuarios()
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo eliminar el usuario: {e}")

    def _limpiar_filtro(self):
        self.search_var.set("")
        self.cargar_usuarios()

    def volver_caja(self):
        from views.caja import CajaWindow
        for widget in self.parent.winfo_children():
            widget.destroy()
        CajaWindow(self.parent, self.app, self.usuario)
