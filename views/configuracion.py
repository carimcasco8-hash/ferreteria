import customtkinter as ctk
from tkinter import filedialog, messagebox

from controllers.caja_controller import CajaController


class ConfiguracionWindow:
    def __init__(self, parent, app, usuario):
        self.parent = parent
        self.app = app
        self.usuario = usuario
        self.controller = CajaController()
        self.campos = {}

        self.frame = ctk.CTkFrame(self.parent, corner_radius=10)
        self.frame.pack(fill="both", expand=True, padx=10, pady=10)

        self._crear_barra_superior()
        self._crear_formulario()
        self.cargar_configuracion()

    def _crear_barra_superior(self):
        barra = ctk.CTkFrame(self.frame, height=40, corner_radius=5)
        barra.pack(fill="x", padx=10, pady=(10, 5))

        titulo = ctk.CTkLabel(barra, text="Configuración", font=("Arial", 18, "bold"))
        titulo.pack(side="left", padx=10)

        btn_volver = ctk.CTkButton(barra, text="Volver a Caja", command=self.volver_caja, width=130)
        btn_volver.pack(side="right", padx=5)

    def _crear_formulario(self):
        contenedor = ctk.CTkScrollableFrame(self.frame)
        contenedor.pack(fill="both", expand=True, padx=10, pady=10)

        seccion_comercio = ctk.CTkFrame(contenedor)
        seccion_comercio.pack(fill="x", pady=(0, 12))
        ctk.CTkLabel(seccion_comercio, text="Datos del comercio", font=("Arial", 15, "bold")).pack(anchor="w", padx=12, pady=(12, 6))

        for clave, etiqueta in [
            ("nombre", "Nombre del comercio"),
            ("direccion", "Dirección"),
            ("telefono", "Teléfono"),
            ("instagram", "Instagram"),
            ("facebook", "Facebook"),
        ]:
            self._agregar_entry(seccion_comercio, clave, etiqueta)

        seccion_ticket = ctk.CTkFrame(contenedor)
        seccion_ticket.pack(fill="x", pady=(0, 12))
        ctk.CTkLabel(seccion_ticket, text="Ticket e impresión", font=("Arial", 15, "bold")).pack(anchor="w", padx=12, pady=(12, 6))

        self._agregar_entry(seccion_ticket, "impresora", "Nombre de impresora")
        self._agregar_entry(seccion_ticket, "ticket_footer", "Texto final del ticket")

        ctk.CTkLabel(seccion_ticket, text="Logo", font=("Arial", 12)).pack(anchor="w", padx=12, pady=(8, 2))
        logo_frame = ctk.CTkFrame(seccion_ticket)
        logo_frame.pack(fill="x", padx=12, pady=(0, 10))
        logo_entry = ctk.CTkEntry(logo_frame)
        logo_entry.pack(side="left", fill="x", expand=True, padx=(0, 8))
        self.campos["logo"] = logo_entry
        ctk.CTkButton(logo_frame, text="Seleccionar", command=self.seleccionar_logo, width=110).pack(side="right")

        acciones = ctk.CTkFrame(contenedor)
        acciones.pack(fill="x", pady=(4, 0))
        ctk.CTkButton(acciones, text="Guardar", command=self.guardar, width=140, fg_color="green").pack(side="left", padx=8, pady=10)
        ctk.CTkButton(acciones, text="Vista previa", command=self.vista_previa_ticket, width=140).pack(side="left", padx=8, pady=10)

    def _agregar_entry(self, parent, clave, etiqueta):
        ctk.CTkLabel(parent, text=etiqueta, font=("Arial", 12)).pack(anchor="w", padx=12, pady=(8, 2))
        entry = ctk.CTkEntry(parent)
        entry.pack(fill="x", padx=12, pady=(0, 4))
        self.campos[clave] = entry

    def seleccionar_logo(self):
        ruta = filedialog.askopenfilename(
            title="Seleccionar logo",
            filetypes=[("Imágenes", "*.png *.jpg *.jpeg *.gif *.bmp"), ("Todos los archivos", "*.*")]
        )
        if ruta:
            self.campos["logo"].delete(0, "end")
            self.campos["logo"].insert(0, ruta)

    def cargar_configuracion(self):
        config = self.controller.obtener_configuracion() or {}
        for clave, entry in self.campos.items():
            entry.delete(0, "end")
            entry.insert(0, str(config.get(clave) or ""))

    def _obtener_datos(self):
        return {clave: entry.get().strip() for clave, entry in self.campos.items()}

    def guardar(self):
        datos = self._obtener_datos()
        if not datos["nombre"]:
            messagebox.showwarning("Advertencia", "Ingrese el nombre del comercio")
            return
        try:
            self.controller.guardar_configuracion(datos)
            messagebox.showinfo("Éxito", "Configuración guardada correctamente")
        except Exception as exc:
            messagebox.showerror("Error", f"No se pudo guardar la configuración: {exc}")

    def vista_previa_ticket(self):
        datos = self._obtener_datos()
        ticket = self.controller._generar_texto_ticket(
            {"total": 1234.5},
            [{"descripcion": "Producto de ejemplo", "cantidad": 2, "precio": 617.25, "subtotal": 1234.5}],
            datos,
        )

        ventana = ctk.CTkToplevel(self.app)
        ventana.title("Vista previa del ticket")
        ventana.geometry("400x520")
        ventana.transient(self.app)

        texto = ctk.CTkTextbox(ventana, font=("Courier", 10))
        texto.pack(fill="both", expand=True, padx=10, pady=10)
        texto.insert("1.0", ticket)
        texto.configure(state="disabled")

        ctk.CTkButton(ventana, text="Cerrar", command=ventana.destroy).pack(pady=(0, 10))

    def volver_caja(self):
        from views.caja import CajaWindow
        for widget in self.parent.winfo_children():
            widget.destroy()
        CajaWindow(self.parent, self.app, self.usuario)
