import customtkinter as ctk
from tkinter import filedialog, messagebox, Toplevel
import json
from database.database import Database
from controllers.caja_controller import CajaController
from models.producto import Producto

class CajaWindow:
    def __init__(self, parent, app, usuario):
        self.parent = parent
        self.app = app
        self.usuario = usuario
        self.db = Database()
        self.controller = CajaController()
        self.permisos = self._cargar_permisos(usuario.get('permisos'))

        # Variables de búsqueda
        self.search_var = ctk.StringVar()
        self.search_var.trace('w', self.on_search)

        # Frame principal
        self.frame = ctk.CTkFrame(self.parent, corner_radius=10)
        self.frame.pack(fill="both", expand=True, padx=10, pady=10)

        # Barra superior con usuario y cerrar sesión
        self._crear_barra_superior()

        # Layout: izquierda (búsqueda y productos) y derecha (carrito)
        self.frame_content = ctk.CTkFrame(self.frame)
        self.frame_content.pack(fill="both", expand=True, padx=10, pady=10)

        # Panel izquierdo
        self.panel_izquierdo = ctk.CTkFrame(self.frame_content, width=400)
        self.panel_izquierdo.pack(side="left", fill="both", expand=True, padx=(0, 10))

        # Panel derecho
        self.panel_derecho = ctk.CTkFrame(self.frame_content, width=300)
        self.panel_derecho.pack(side="right", fill="both", expand=True)

        # Construir paneles
        self._crear_panel_busqueda()
        self._crear_lista_productos()
        self._crear_panel_carrito()
        self._crear_panel_totales()

        # Cargar productos iniciales
        self.cargar_productos()

    def _crear_barra_superior(self):
        """Barra superior con nombre de usuario, botones de navegación y cerrar sesión."""
        barra = ctk.CTkFrame(self.frame, height=40, corner_radius=5)
        barra.pack(fill="x", padx=10, pady=(10, 5))

        label_usuario = ctk.CTkLabel(barra, text=f"👤 {self.usuario['nombre']} ({self.usuario['rol']})", 
                                 font=("Arial", 14))
        label_usuario.pack(side="left", padx=10)

        # Botones de navegación
        btn_productos = ctk.CTkButton(barra, text="📦 Productos", command=self.ir_productos, width=100)
        btn_productos.pack(side="left", padx=5)

        if self.tiene_permiso("ver_dashboard"):
            btn_dashboard = ctk.CTkButton(barra, text="📈 Dashboard", command=self.ir_dashboard, width=100)
            btn_dashboard.pack(side="left", padx=5)

        btn_ventas = ctk.CTkButton(barra, text="🧾 Ventas", command=self.ir_ventas, width=100)
        btn_ventas.pack(side="left", padx=5)

        btn_config = ctk.CTkButton(barra, text="⚙️ Configuración", command=self.ir_configuracion, width=140)
        btn_config.pack(side="left", padx=5)

        if self.tiene_permiso("gestionar_usuarios"):
            btn_usuarios = ctk.CTkButton(barra, text="👥 Usuarios", command=self.ir_usuarios, width=100)
            btn_usuarios.pack(side="left", padx=5)

        btn_cambiar_pass = ctk.CTkButton(barra, text="🔑 Cambiar contraseña", command=self.cambiar_contrasena, width=160)
        btn_cambiar_pass.pack(side="right", padx=5)

        btn_cerrar = ctk.CTkButton(barra, text="Cerrar Sesión", width=100, height=30,
                               command=self.cerrar_sesion)
        btn_cerrar.pack(side="right", padx=10)

    def ir_dashboard(self):
        """Navega al dashboard."""
        if not self.tiene_permiso("ver_dashboard"):
            messagebox.showerror("Acceso denegado", "No tienes permiso para ver el dashboard")
            return
        from views.dashboard import DashboardWindow
        for widget in self.parent.winfo_children():
            widget.destroy()
        DashboardWindow(self.parent, self.app, self.usuario)

    def tiene_permiso(self, permiso):
        if self.usuario.get('rol') == 'Administrador':
            return True
        return permiso in self.permisos

    def _cargar_permisos(self, permisos):
        try:
            if isinstance(permisos, str):
                return json.loads(permisos) if permisos else []
            return permisos or []
        except Exception:
            return []

    def ir_productos(self):
        """Navega a la vista de productos."""
        from views.productos import ProductosWindow
        for widget in self.parent.winfo_children():
            widget.destroy()
        ProductosWindow(self.parent, self.app, self.usuario)

    def ir_configuracion(self):
        """Navega a la configuración del comercio y ticket."""
        from views.configuracion import ConfiguracionWindow
        for widget in self.parent.winfo_children():
            widget.destroy()
        ConfiguracionWindow(self.parent, self.app, self.usuario)

    def ir_ventas(self):
        from views.ventas import VentasWindow
        for widget in self.parent.winfo_children():
            widget.destroy()
        VentasWindow(self.parent, self.app, self.usuario)

    def ir_usuarios(self):
        from views.usuarios import UsuariosWindow
        for widget in self.parent.winfo_children():
            widget.destroy()
        UsuariosWindow(self.parent, self.app, self.usuario)

    def cambiar_contrasena(self):
        dialog = ctk.CTkToplevel(self.app)
        dialog.title("Cambiar contraseña")
        dialog.geometry("420x320")
        dialog.transient(self.app)
        dialog.grab_set()

        ctk.CTkLabel(dialog, text="Contraseña actual:", font=("Arial", 12)).pack(anchor="w", padx=20, pady=(20, 5))
        current_pass = ctk.CTkEntry(dialog, show="*", width=360)
        current_pass.pack(padx=20)

        ctk.CTkLabel(dialog, text="Nueva contraseña:", font=("Arial", 12)).pack(anchor="w", padx=20, pady=(15, 5))
        new_pass = ctk.CTkEntry(dialog, show="*", width=360)
        new_pass.pack(padx=20)

        ctk.CTkLabel(dialog, text="Confirmar nueva contraseña:", font=("Arial", 12)).pack(anchor="w", padx=20, pady=(15, 5))
        confirm_pass = ctk.CTkEntry(dialog, show="*", width=360)
        confirm_pass.pack(padx=20)

        btn_guardar = ctk.CTkButton(dialog, text="Guardar", width=120,
                                   command=lambda: self._guardar_nueva_contrasena(dialog,
                                                                                current_pass.get().strip(),
                                                                                new_pass.get().strip(),
                                                                                confirm_pass.get().strip()))
        btn_guardar.pack(pady=20)

    def _guardar_nueva_contrasena(self, dialog, actual, nueva, confirmacion):
        if not actual or not nueva or not confirmacion:
            messagebox.showwarning("Advertencia", "Complete todos los campos")
            return
        if nueva != confirmacion:
            messagebox.showerror("Error", "Las contraseñas nuevas no coinciden")
            return
        if len(nueva) < 6:
            messagebox.showwarning("Advertencia", "La contraseña debe tener al menos 6 caracteres")
            return

        usuario_actual = self.db.verificar_credenciales(self.usuario['usuario'], actual)
        if not usuario_actual:
            messagebox.showerror("Error", "La contraseña actual es incorrecta")
            return

        try:
            self.db.cambiar_password(self.usuario['id'], nueva)
            messagebox.showinfo("Éxito", "Contraseña actualizada correctamente")
            dialog.destroy()
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo cambiar la contraseña: {e}")




    def _crear_panel_busqueda(self):
        """Panel de búsqueda de productos."""
        frame_busqueda = ctk.CTkFrame(self.panel_izquierdo)
        frame_busqueda.pack(fill="x", pady=(0, 10))

        ctk.CTkLabel(frame_busqueda, text="Buscar producto:", font=("Arial", 14)).pack(anchor="w")

        entry_busqueda = ctk.CTkEntry(frame_busqueda, textvariable=self.search_var, 
                                      placeholder_text="Código, nombre o código de barras (Ctrl+Enter=Cobrar)")
        entry_busqueda.pack(fill="x", pady=5)
        entry_busqueda.focus()
        entry_busqueda.bind("<Control-Return>", lambda e: self.cobrar())
        entry_busqueda.bind("<F5>", lambda e: self.cargar_productos())

        ctk.CTkLabel(frame_busqueda, text="F5: Recargar  |  Ctrl+Enter: Cobrar  |  F11: Pantalla completa",
                    font=("Arial", 9)).pack(anchor="w")

        # Botones de acción rápida
        frame_botones = ctk.CTkFrame(frame_busqueda)
        frame_botones.pack(fill="x", pady=5)

        btn_articulo_libre = ctk.CTkButton(frame_botones, text="➕ Artículo Libre", 
                                          command=self.abrir_articulo_libre, width=120)
        btn_articulo_libre.pack(side="left", padx=2)

        btn_limpiar = ctk.CTkButton(frame_botones, text="🗑️ Limpiar", 
                                   command=self.limpiar_carrito, width=80, fg_color="red")
        btn_limpiar.pack(side="right", padx=2)

    def _crear_lista_productos(self):
        """Lista de productos disponibles."""
        frame_lista = ctk.CTkFrame(self.panel_izquierdo)
        frame_lista.pack(fill="both", expand=True)

        ctk.CTkLabel(frame_lista, text="Productos:", font=("Arial", 14)).pack(anchor="w")

        # Scrollable frame para productos
        self.scrollable_frame = ctk.CTkScrollableFrame(frame_lista)
        self.scrollable_frame.pack(fill="both", expand=True, pady=5)

    def _crear_panel_carrito(self):
        """Panel del carrito de compras."""
        frame_carrito = ctk.CTkFrame(self.panel_derecho)
        frame_carrito.pack(fill="both", expand=True)

        ctk.CTkLabel(frame_carrito, text="Carrito:", font=("Arial", 14, "bold")).pack(anchor="w")

        # Scrollable frame para el carrito
        self.scrollable_carrito = ctk.CTkScrollableFrame(frame_carrito)
        self.scrollable_carrito.pack(fill="both", expand=True, pady=5)

        self.detalle_widgets = []  # Para almacenar referencias

    def _crear_panel_totales(self):
        """Panel de totales y botones de cobro."""
        frame_totales = ctk.CTkFrame(self.panel_derecho)
        frame_totales.pack(fill="x", pady=(10, 0))

        self.label_total = ctk.CTkLabel(frame_totales, text="TOTAL: $0.00", 
                                        font=("Arial", 20, "bold"))
        self.label_total.pack(pady=5)

        frame_botones = ctk.CTkFrame(frame_totales)
        frame_botones.pack(fill="x", pady=5)

        btn_cobrar = ctk.CTkButton(frame_botones, text="💰 Cobrar", 
                                  command=self.cobrar, width=120, height=40,
                                  fg_color="green")
        btn_cobrar.pack(side="left", padx=5, expand=True)

        btn_imprimir = ctk.CTkButton(frame_botones, text="🖨️ Imprimir", 
                                    command=self.imprimir_ticket, width=120, height=40,
                                    fg_color="blue")
        btn_imprimir.pack(side="right", padx=5, expand=True)

    # -------- Funcionalidad --------

    def cargar_productos(self, texto=""):
        """Carga productos en el scrollable frame."""
        # Limpiar widgets anteriores
        for widget in self.scrollable_frame.winfo_children():
            widget.destroy()

        productos = self.controller.buscar_productos(texto) if texto else self.controller.buscar_productos("")

        for producto in productos:
            self._agregar_widget_producto(producto)

    def _agregar_widget_producto(self, producto):
        """Crea un widget para un producto en la lista."""
        frame = ctk.CTkFrame(self.scrollable_frame)
        frame.pack(fill="x", pady=2)

        # Mostrar información
        text = f"{producto.descripcion} - ${producto.precio:.2f} (Stock: {producto.stock})"
        label = ctk.CTkLabel(frame, text=text, anchor="w", font=("Arial", 12))
        label.pack(side="left", fill="x", expand=True, padx=5)

        # Botón "+" que abre diálogo de cantidad
        btn_agregar = ctk.CTkButton(frame, text="+", width=30, 
                                   command=lambda p=producto: self.preguntar_cantidad(p))
        btn_agregar.pack(side="right", padx=5)

        # Doble clic también abre diálogo de cantidad
        frame.bind("<Double-Button-1>", lambda e, p=producto: self.preguntar_cantidad(p))
        label.bind("<Double-Button-1>", lambda e, p=producto: self.preguntar_cantidad(p))

    def preguntar_cantidad(self, producto):
        """Abre un diálogo para ingresar la cantidad deseada del producto."""
        # Crear ventana emergente
        dialog = ctk.CTkToplevel(self.app)
        dialog.title("Cantidad")
        dialog.geometry("300x200")
        dialog.transient(self.app)
        dialog.grab_set()

        # Centrar
        dialog.update_idletasks()
        x = (dialog.winfo_screenwidth() // 2) - 150
        y = (dialog.winfo_screenheight() // 2) - 100
        dialog.geometry(f"300x200+{x}+{y}")

        ctk.CTkLabel(dialog, text=f"Agregar '{producto.descripcion}'", font=("Arial", 14, "bold")).pack(pady=10)
        ctk.CTkLabel(dialog, text="Cantidad:").pack()
        entry_cant = ctk.CTkEntry(dialog, width=200)
        entry_cant.pack(pady=5)
        entry_cant.insert(0, "1")
        entry_cant.focus()

        def confirmar():
            try:
                cantidad = int(entry_cant.get())
                if cantidad <= 0:
                    messagebox.showerror("Error", "La cantidad debe ser mayor a 0")
                    return
                self.agregar_al_carrito(producto, cantidad)
                dialog.destroy()
            except ValueError:
                messagebox.showerror("Error", "Ingrese un número válido")

        def cancelar():
            dialog.destroy()

        # Botones
        frame_btns = ctk.CTkFrame(dialog)
        frame_btns.pack(pady=15)

        btn_ok = ctk.CTkButton(frame_btns, text="Agregar", command=confirmar, width=80)
        btn_ok.pack(side="left", padx=5)

        btn_cancel = ctk.CTkButton(frame_btns, text="Cancelar", command=cancelar, width=80)
        btn_cancel.pack(side="left", padx=5)

        # Enter confirma
        dialog.bind("<Return>", lambda e: confirmar())
        dialog.bind("<Escape>", lambda e: cancelar())

    def agregar_al_carrito(self, producto, cantidad=1):
        """Agrega producto al carrito con la cantidad especificada."""
        try:
            self.controller.agregar_detalle(producto, cantidad)
            self.actualizar_carrito()
        except ValueError as e:
            messagebox.showerror("Error", str(e))

    def actualizar_carrito(self):
        """Actualiza la vista del carrito."""
        # Limpiar widgets del carrito
        for widget in self.scrollable_carrito.winfo_children():
            widget.destroy()

        self.detalle_widgets = []

        for i, detalle in enumerate(self.controller.detalles_actuales):
            frame = ctk.CTkFrame(self.scrollable_carrito)
            frame.pack(fill="x", pady=2)

            # Descripción
            desc = detalle.descripcion
            if len(desc) > 25:
                desc = desc[:22] + "..."
            label = ctk.CTkLabel(frame, text=desc, anchor="w", width=150)
            label.pack(side="left", padx=5)

            # Cantidad con botones +/-
            frame_cant = ctk.CTkFrame(frame)
            frame_cant.pack(side="left", padx=5)

            btn_menos = ctk.CTkButton(frame_cant, text="-", width=25, 
                                     command=lambda idx=i: self.modificar_cantidad(idx, -1))
            btn_menos.pack(side="left")

            label_cant = ctk.CTkLabel(frame_cant, text=str(detalle.cantidad), width=30)
            label_cant.pack(side="left")

            btn_mas = ctk.CTkButton(frame_cant, text="+", width=25,
                                   command=lambda idx=i: self.modificar_cantidad(idx, 1))
            btn_mas.pack(side="left")

            # Precio y subtotal
            precio_label = ctk.CTkLabel(frame, text=f"${detalle.precio:.2f}", width=60)
            precio_label.pack(side="left", padx=5)

            subtotal_label = ctk.CTkLabel(frame, text=f"${detalle.subtotal:.2f}", width=70)
            subtotal_label.pack(side="left", padx=5)

            # Botón eliminar
            btn_eliminar = ctk.CTkButton(frame, text="✕", width=25, fg_color="red",
                                        command=lambda idx=i: self.eliminar_detalle(idx))
            btn_eliminar.pack(side="right", padx=5)

            self.detalle_widgets.append({
                'frame': frame,
                'label_cant': label_cant,
                'subtotal_label': subtotal_label
            })

        # Actualizar total
        total = self.controller.get_total()
        self.label_total.configure(text=f"TOTAL: ${total:.2f}")

    def modificar_cantidad(self, index, delta):
        """Modifica la cantidad de un detalle en el carrito."""
        try:
            detalle = self.controller.detalles_actuales[index]
            nueva_cantidad = detalle.cantidad + delta
            if nueva_cantidad < 1:
                self.controller.eliminar_detalle(index)
            else:
                self.controller.modificar_cantidad(index, nueva_cantidad)
            self.actualizar_carrito()
        except (IndexError, ValueError) as e:
            messagebox.showerror("Error", str(e))

    def eliminar_detalle(self, index):
        """Elimina un detalle del carrito."""
        try:
            self.controller.eliminar_detalle(index)
            self.actualizar_carrito()
        except IndexError as e:
            messagebox.showerror("Error", str(e))

    def limpiar_carrito(self):
        """Limpia todo el carrito."""
        if self.controller.detalles_actuales and messagebox.askyesno("Confirmar", 
                                                                      "¿Seguro que deseas vaciar el carrito?"):
            self.controller.detalles_actuales = []
            self.actualizar_carrito()

    def on_search(self, *args):
        """Evento de búsqueda."""
        texto = self.search_var.get().strip()
        self.cargar_productos(texto)

    def abrir_articulo_libre(self):
        """Abre ventana para agregar artículo libre."""
        ventana = ctk.CTkToplevel(self.app)
        ventana.title("Artículo Libre")
        ventana.geometry("400x300")
        ventana.transient(self.app)
        ventana.grab_set()

        # Centrar ventana
        ventana.update_idletasks()
        x = (ventana.winfo_screenwidth() // 2) - 200
        y = (ventana.winfo_screenheight() // 2) - 150
        ventana.geometry(f"400x300+{x}+{y}")

        ctk.CTkLabel(ventana, text="Artículo Libre", font=("Arial", 16, "bold")).pack(pady=10)

        ctk.CTkLabel(ventana, text="Descripción:").pack(anchor="w", padx=20)
        entry_desc = ctk.CTkEntry(ventana, width=250)
        entry_desc.pack(pady=5, padx=20)

        ctk.CTkLabel(ventana, text="Cantidad:").pack(anchor="w", padx=20)
        entry_cant = ctk.CTkEntry(ventana, width=250)
        entry_cant.insert(0, "1")
        entry_cant.pack(pady=5, padx=20)

        ctk.CTkLabel(ventana, text="Precio unitario:").pack(anchor="w", padx=20)
        entry_precio = ctk.CTkEntry(ventana, width=250)
        entry_precio.pack(pady=5, padx=20)

        def agregar():
            try:
                desc = entry_desc.get().strip()
                cant = int(entry_cant.get())
                precio = float(entry_precio.get())
                if not desc:
                    messagebox.showerror("Error", "Ingrese una descripción")
                    return
                if cant <= 0:
                    messagebox.showerror("Error", "Cantidad debe ser mayor a 0")
                    return
                self.controller.agregar_articulo_libre(desc, cant, precio)
                self.actualizar_carrito()
                ventana.destroy()
            except ValueError:
                messagebox.showerror("Error", "Cantidad y precio deben ser números válidos")

        btn_agregar = ctk.CTkButton(ventana, text="Agregar", command=agregar, width=200)
        btn_agregar.pack(pady=20)

        entry_desc.focus()

    def cobrar(self):
        """Procesa el cobro de la venta."""
        if not self.controller.detalles_actuales:
            messagebox.showerror("Error", "El carrito está vacío")
            return

        if messagebox.askyesno("Confirmar", f"Total a cobrar: ${self.controller.get_total():.2f}\n¿Confirmar venta?"):
            try:
                venta_id = self.controller.guardar_venta(usuario=self.usuario.get('usuario', ''))
                messagebox.showinfo("Éxito", f"Venta #{venta_id} registrada correctamente")
                # Opción de imprimir ticket
                if messagebox.askyesno("Imprimir", "¿Desea imprimir el ticket?"):
                    resultado = self.controller.imprimir_ticket(venta_id)
                    if isinstance(resultado, tuple):
                        impreso, ticket = resultado
                        if not impreso:
                            messagebox.showwarning("Impresión", "No se pudo enviar el ticket a la impresora. Se mostrará una vista previa.")
                            self.mostrar_ticket_preview(ticket)
                        else:
                            messagebox.showinfo("Impresión", "Ticket enviado a la impresora correctamente.")
                    else:
                        self.mostrar_ticket_preview(resultado)
                self.actualizar_carrito()
                self.cargar_productos()  # Recargar productos para actualizar stock
            except Exception as e:
                messagebox.showerror("Error", f"Error al procesar la venta: {str(e)}")

    def imprimir_ticket(self):
        """Imprime el ticket de la venta actual (sin guardar)."""
        if not self.controller.detalles_actuales:
            messagebox.showerror("Error", "El carrito está vacío")
            return
        # Simular impresión
        try:
            # Crear venta temporal para imprimir
            from models.venta import Venta
            venta_tmp = Venta(subtotal=self.controller.get_subtotal(), 
                             total=self.controller.get_total())
            # Generar ticket y mostrar en consola
            ticket = self.controller._generar_texto_ticket(
                {'total': venta_tmp.total},
                [{'descripcion': d.descripcion, 'cantidad': d.cantidad, 
                  'precio': d.precio, 'subtotal': d.subtotal} for d in self.controller.detalles_actuales],
                self.controller.db.execute_query("SELECT * FROM configuracion WHERE id=1")[0]
            )
            # Mostrar en ventana emergente
            self.mostrar_ticket_preview(ticket)
        except Exception as e:
            messagebox.showerror("Error", f"Error al generar ticket: {str(e)}")

    def mostrar_ticket_preview(self, ticket_text):
        """Muestra una vista previa del ticket."""
        ventana = ctk.CTkToplevel(self.app)
        ventana.title("Vista previa del ticket")
        ventana.geometry("400x500")
        ventana.transient(self.app)

        text_widget = ctk.CTkTextbox(ventana, font=("Courier", 10))
        text_widget.pack(fill="both", expand=True, padx=10, pady=10)
        text_widget.insert("1.0", ticket_text)
        text_widget.configure(state="disabled")

        btn_cerrar = ctk.CTkButton(ventana, text="Cerrar", command=ventana.destroy)
        btn_cerrar.pack(pady=10)

    def cerrar_sesion(self):
        """Cierra sesión y vuelve al login."""
        if messagebox.askyesno("Cerrar Sesión", "¿Seguro que deseas cerrar sesión?"):
            self.app.show_login()
