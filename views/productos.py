import customtkinter as ctk
from tkinter import filedialog, messagebox
from controllers.producto_controller import ProductoController
from controllers.stock_controller import StockController
from models.producto import Producto
from PIL import Image, ImageTk
import json
import os
import shutil
import io
import barcode
from barcode.writer import ImageWriter
from tkinter import Toplevel

class ProductosWindow:
    def __init__(self, parent, app, usuario):
        self.parent = parent
        self.app = app
        self.usuario = usuario
        self.controller = ProductoController()
        self.stock_controller = StockController()
        self.productos = []
        self.imagen_cache = {}  # Cache para imágenes

        # Frame principal
        self.frame = ctk.CTkFrame(self.parent, corner_radius=10)
        self.frame.pack(fill="both", expand=True, padx=10, pady=10)

        # Barra superior con título y botón volver
        self._crear_barra_superior()

        # Panel de búsqueda
        self._crear_panel_busqueda()

        # Tabla de productos
        self._crear_tabla_productos()

        # Cargar productos
        self.cargar_productos()

    def _crear_barra_superior(self):
        barra = ctk.CTkFrame(self.frame, height=40, corner_radius=5)
        barra.pack(fill="x", padx=10, pady=(10, 5))

        titulo = ctk.CTkLabel(barra, text="Gestion de Productos", font=("Arial", 18, "bold"))
        titulo.pack(side="left", padx=10)

        btn_caja = ctk.CTkButton(barra, text="Caja", command=self.volver_caja, width=80)
        btn_caja.pack(side="right", padx=5)

        btn_dashboard = ctk.CTkButton(barra, text="Dashboard", command=self.ir_dashboard, width=90)
        btn_dashboard.pack(side="right", padx=5)

        if self.usuario['rol'] == 'Administrador':
            btn_agregar = ctk.CTkButton(barra, text="Agregar", command=self.abrir_agregar, width=100)
            btn_agregar.pack(side="right", padx=5)

        if self._puede_gestionar_stock():
            btn_importar = ctk.CTkButton(barra, text="Importar Excel", command=self.importar_excel, width=120)
            btn_importar.pack(side="right", padx=5)

        btn_ventas = ctk.CTkButton(barra, text="Ventas", command=self.ir_ventas, width=80)
        btn_ventas.pack(side="right", padx=5)

    def _crear_panel_busqueda(self):
        """Panel de búsqueda."""
        frame_busqueda = ctk.CTkFrame(self.frame)
        frame_busqueda.pack(fill="x", padx=10, pady=10)

        self.search_var = ctk.StringVar()
        self.search_var.trace('w', self.on_search)

        entry_busqueda = ctk.CTkEntry(frame_busqueda, textvariable=self.search_var,
                                      placeholder_text="Buscar por código, nombre o categoría...")
        entry_busqueda.pack(side="left", fill="x", expand=True, padx=(0, 10))

        btn_buscar = ctk.CTkButton(frame_busqueda, text="🔍 Buscar", width=80,
                                  command=self.cargar_productos)
        btn_buscar.pack(side="right")

    def _crear_tabla_productos(self):
        """Tabla de productos con scroll."""
        frame_tabla = ctk.CTkFrame(self.frame)
        frame_tabla.pack(fill="both", expand=True, padx=10, pady=10)

        # Encabezados
        headers = ["Código", "Descripción", "Categoría", "Precio", "Stock", "Acciones"]
        for i, header in enumerate(headers):
            label = ctk.CTkLabel(frame_tabla, text=header, font=("Arial", 12, "bold"))
            label.grid(row=0, column=i, padx=5, pady=5, sticky="w")
            if i == 0:
                label.grid_configure(sticky="w")
            elif i == len(headers) - 1:
                label.grid_configure(sticky="e")
            else:
                label.grid_configure(sticky="w")

        # Scrollable frame para los productos
        self.scrollable_frame = ctk.CTkScrollableFrame(frame_tabla)
        self.scrollable_frame.grid(row=1, column=0, columnspan=len(headers), sticky="nsew", pady=5)

        # Configurar grid weights
        frame_tabla.grid_columnconfigure(0, weight=1)   # Código
        frame_tabla.grid_columnconfigure(1, weight=3)   # Descripción
        frame_tabla.grid_columnconfigure(2, weight=1)   # Categoría
        frame_tabla.grid_columnconfigure(3, weight=1)   # Precio
        frame_tabla.grid_columnconfigure(4, weight=1)   # Stock
        frame_tabla.grid_columnconfigure(5, weight=1)   # Acciones
        frame_tabla.grid_rowconfigure(1, weight=1)

        # Almacenar referencias a los widgets de acciones
        self.acciones_widgets = []

    def cargar_productos(self, *args):
        """Carga los productos en la tabla."""
        # Limpiar widgets anteriores
        for widget in self.scrollable_frame.winfo_children():
            widget.destroy()
        self.acciones_widgets = []

        texto = self.search_var.get().strip()
        if texto:
            self.productos = self.controller.buscar(texto)
        else:
            self.productos = self.controller.obtener_todos()

        # Mostrar productos
        for i, producto in enumerate(self.productos):
            self._agregar_fila_producto(i, producto)

    def _agregar_fila_producto(self, index, producto):
        """Agrega una fila de producto en la tabla."""
        # Código
        label_codigo = ctk.CTkLabel(self.scrollable_frame, text=producto.codigo)
        label_codigo.grid(row=index, column=0, padx=5, pady=2, sticky="w")

        # Descripción
        label_desc = ctk.CTkLabel(self.scrollable_frame, text=producto.descripcion)
        label_desc.grid(row=index, column=1, padx=5, pady=2, sticky="w")

        # Categoría
        label_cat = ctk.CTkLabel(self.scrollable_frame, text=producto.categoria or "-")
        label_cat.grid(row=index, column=2, padx=5, pady=2, sticky="w")

        # Precio
        label_precio = ctk.CTkLabel(self.scrollable_frame, text=f"${producto.precio:.2f}")
        label_precio.grid(row=index, column=3, padx=5, pady=2, sticky="w")

        # Stock con color
        stock_color = "green"
        if producto.stock < producto.stock_minimo and producto.stock_minimo > 0:
            stock_color = "red"
        elif producto.stock <= producto.stock_minimo * 2 and producto.stock_minimo > 0:
            stock_color = "orange"
        label_stock = ctk.CTkLabel(self.scrollable_frame, text=str(producto.stock),
                                   text_color=stock_color)
        label_stock.grid(row=index, column=4, padx=5, pady=2, sticky="w")

        # Acciones
        if self.usuario['rol'] == 'Administrador' or self._puede_gestionar_stock():
            frame_acciones = ctk.CTkFrame(self.scrollable_frame)
            frame_acciones.grid(row=index, column=5, padx=5, pady=2)

            if self._puede_gestionar_stock():
                btn_stock = ctk.CTkButton(frame_acciones, text="Stock", width=58,
                                          command=lambda p=producto: self.ajustar_stock(p))
                btn_stock.pack(side="left", padx=2)

            btn_barcode = ctk.CTkButton(frame_acciones, text="Cod.Bar", width=58,
                                       command=lambda p=producto: self.generar_codigo_barras(p))
            btn_barcode.pack(side="left", padx=2)

            btn_historial = ctk.CTkButton(frame_acciones, text="Mov.", width=40,
                                         command=lambda p=producto: self.ver_historial_stock(p))
            btn_historial.pack(side="left", padx=2)

            if self.usuario['rol'] == 'Administrador':
                btn_editar = ctk.CTkButton(frame_acciones, text="Editar", width=58,
                                          command=lambda p=producto: self.abrir_editar(p))
                btn_editar.pack(side="left", padx=2)

                btn_eliminar = ctk.CTkButton(frame_acciones, text="Eliminar", width=68,
                                            fg_color="red", hover_color="#8B0000",
                                            command=lambda p=producto: self.eliminar_producto(p))
                btn_eliminar.pack(side="left", padx=2)

            self.acciones_widgets.append(frame_acciones)

    def on_search(self, *args):
        """Evento de búsqueda en tiempo real."""
        self.cargar_productos()

    def abrir_agregar(self):
        """Abre ventana para agregar un nuevo producto."""
        self.abrir_formulario()

    def abrir_editar(self, producto):
        """Abre ventana para editar un producto existente."""
        self.abrir_formulario(producto)

    def abrir_formulario(self, producto=None):
        """Abre el formulario de producto (agregar/editar)."""
        ventana = ctk.CTkToplevel(self.app)
        titulo = "Agregar Producto" if producto is None else "Editar Producto"
        ventana.title(titulo)
        ventana.geometry("600x700")
        ventana.transient(self.app)
        ventana.grab_set()

        # Centrar ventana
        ventana.update_idletasks()
        x = (ventana.winfo_screenwidth() // 2) - 300
        y = (ventana.winfo_screenheight() // 2) - 350
        ventana.geometry(f"600x700+{x}+{y}")

        # Frame con scroll
        scroll_frame = ctk.CTkScrollableFrame(ventana)
        scroll_frame.pack(fill="both", expand=True, padx=20, pady=20)

        # Campos del formulario
        campos = {}
        labels = {
            'codigo': "Código*:",
            'codigo_barras': "Código de Barras:",
            'descripcion': "Descripción*:",
            'categoria': "Categoría:",
            'costo': "Costo:",
            'precio': "Precio de Venta*:",
            'precio_mayorista': "Precio Mayorista:",
            'cantidad_mayorista': "Cantidad para Mayorista:",
            'stock': "Stock:",
            'stock_minimo': "Stock Mínimo:"
        }

        entry_width = 300

        for campo, label_text in labels.items():
            ctk.CTkLabel(scroll_frame, text=label_text, font=("Arial", 12)).pack(anchor="w", pady=(10, 0))
            entry = ctk.CTkEntry(scroll_frame, width=entry_width)
            entry.pack(anchor="w", pady=(2, 0))
            if producto:
                valor = getattr(producto, campo, "")
                entry.insert(0, str(valor) if valor is not None else "")
            campos[campo] = entry

        # Campo de imagen
        ctk.CTkLabel(scroll_frame, text="Imagen:", font=("Arial", 12)).pack(anchor="w", pady=(10, 0))
        frame_imagen = ctk.CTkFrame(scroll_frame)
        frame_imagen.pack(anchor="w", pady=(2, 0))

        entry_imagen = ctk.CTkEntry(frame_imagen, width=200)
        entry_imagen.pack(side="left", padx=(0, 5))
        if producto and producto.imagen:
            entry_imagen.insert(0, producto.imagen)

        def seleccionar_imagen():
            archivo = filedialog.askopenfilename(
                title="Seleccionar imagen",
                filetypes=[("Imágenes", "*.png *.jpg *.jpeg *.gif *.bmp")]
            )
            if archivo:
                # Copiar imagen a la carpeta assets
                assets_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "assets")
                os.makedirs(assets_dir, exist_ok=True)
                nombre_archivo = os.path.basename(archivo)
                destino = os.path.join(assets_dir, nombre_archivo)
                shutil.copy2(archivo, destino)
                entry_imagen.delete(0, "end")
                entry_imagen.insert(0, nombre_archivo)

        btn_seleccionar = ctk.CTkButton(frame_imagen, text="Seleccionar", width=80,
                                       command=seleccionar_imagen)
        btn_seleccionar.pack(side="left")
        campos['imagen'] = entry_imagen

        # Botones de guardar/cancelar
        frame_botones = ctk.CTkFrame(scroll_frame)
        frame_botones.pack(pady=20)

        def guardar():
            try:
                # Validar campos obligatorios
                codigo = campos['codigo'].get().strip()
                descripcion = campos['descripcion'].get().strip()
                precio_str = campos['precio'].get().strip()

                if not codigo:
                    messagebox.showerror("Error", "El código es obligatorio")
                    return
                if not descripcion:
                    messagebox.showerror("Error", "La descripción es obligatoria")
                    return
                if not precio_str:
                    messagebox.showerror("Error", "El precio es obligatorio")
                    return

                # Crear objeto producto
                nuevo_producto = Producto(
                    id=producto.id if producto else None,
                    codigo=codigo,
                    codigo_barras=campos['codigo_barras'].get().strip(),
                    descripcion=descripcion,
                    categoria=campos['categoria'].get().strip(),
                    costo=float(campos['costo'].get().strip()) if campos['costo'].get().strip() else 0.0,
                    precio=float(precio_str),
                    precio_mayorista=float(campos['precio_mayorista'].get().strip()) if campos['precio_mayorista'].get().strip() else 0.0,
                    cantidad_mayorista=int(campos['cantidad_mayorista'].get().strip()) if campos['cantidad_mayorista'].get().strip() else 0,
                    stock=int(campos['stock'].get().strip()) if campos['stock'].get().strip() else 0,
                    stock_minimo=int(campos['stock_minimo'].get().strip()) if campos['stock_minimo'].get().strip() else 0,
                    imagen=campos['imagen'].get().strip()
                )

                if producto is None:
                    # Agregar
                    self.controller.agregar(nuevo_producto)
                    messagebox.showinfo("Éxito", "Producto agregado correctamente")
                else:
                    # Editar
                    self.controller.actualizar(nuevo_producto)
                    messagebox.showinfo("Éxito", "Producto actualizado correctamente")

                ventana.destroy()
                self.cargar_productos()

            except ValueError as e:
                messagebox.showerror("Error", str(e))
            except Exception as e:
                messagebox.showerror("Error", f"Error inesperado: {str(e)}")

        btn_guardar = ctk.CTkButton(frame_botones, text="Guardar", command=guardar, width=120)
        btn_guardar.pack(side="left", padx=10)

        btn_cancelar = ctk.CTkButton(frame_botones, text="Cancelar", command=ventana.destroy, width=120)
        btn_cancelar.pack(side="left", padx=10)

        # Si es edición, rellenar campos
        if producto:
            campos['codigo'].configure(state="disabled")  # No permitir cambiar código

        # Enfocar primer campo
        campos['codigo'].focus()

    def eliminar_producto(self, producto):
        """Elimina un producto previa confirmación."""
        if not messagebox.askyesno("Confirmar", f"¿Seguro que deseas eliminar el producto '{producto.descripcion}'?"):
            return
        try:
            self.controller.eliminar(producto.id)
            messagebox.showinfo("Éxito", "Producto eliminado correctamente")
            self.cargar_productos()
        except ValueError as e:
            messagebox.showerror("Error", str(e))
        except Exception as e:
            messagebox.showerror("Error", f"Error al eliminar: {str(e)}")

    def ajustar_stock(self, producto):
        """Abre dialogo para ajustar el stock de un producto."""
        dialog = ctk.CTkToplevel(self.app)
        dialog.title("Ajustar Stock")
        dialog.geometry("360x300")
        dialog.transient(self.app)
        dialog.grab_set()

        dialog.update_idletasks()
        x = (dialog.winfo_screenwidth() // 2) - 180
        y = (dialog.winfo_screenheight() // 2) - 150
        dialog.geometry(f"360x300+{x}+{y}")

        ctk.CTkLabel(dialog, text="Ajustar stock", font=("Arial", 14, "bold")).pack(pady=(12, 4))
        ctk.CTkLabel(dialog, text=producto.descripcion, font=("Arial", 12)).pack(pady=2)
        ctk.CTkLabel(dialog, text=f"Stock actual: {producto.stock}").pack()

        ctk.CTkLabel(dialog, text="Nuevo stock:").pack(pady=(10, 0))
        entry_stock = ctk.CTkEntry(dialog, width=200)
        entry_stock.pack(pady=5)
        entry_stock.insert(0, str(producto.stock))
        entry_stock.focus()

        ctk.CTkLabel(dialog, text="Concepto / Motivo:").pack(pady=(8, 0))
        entry_motivo = ctk.CTkEntry(dialog, width=280, placeholder_text="Ej: Rotura, ajuste, devolución...")
        entry_motivo.pack(pady=5)

        def confirmar():
            try:
                nuevo_stock = int(entry_stock.get())
                if nuevo_stock < 0:
                    messagebox.showerror("Error", "El stock no puede ser negativo")
                    return
                motivo = entry_motivo.get().strip() or "Ajuste manual"
                self.stock_controller.actualizar_stock(
                    producto.id, nuevo_stock,
                    motivo=motivo,
                    usuario=self.usuario.get('usuario', '')
                )
                messagebox.showinfo("Exito", "Stock actualizado correctamente")
                dialog.destroy()
                self.cargar_productos()
            except ValueError:
                messagebox.showerror("Error", "Ingrese un numero valido")

        frame_btns = ctk.CTkFrame(dialog)
        frame_btns.pack(pady=15)
        ctk.CTkButton(frame_btns, text="Guardar", command=confirmar, width=90).pack(side="left", padx=5)
        ctk.CTkButton(frame_btns, text="Cancelar", command=dialog.destroy, width=90).pack(side="left", padx=5)

        dialog.bind("<Return>", lambda e: confirmar())
        dialog.bind("<Escape>", lambda e: dialog.destroy())

    def importar_excel(self):
        """Importa o actualiza productos desde Excel."""
        ruta = filedialog.askopenfilename(
            title="Seleccionar archivo Excel",
            filetypes=[("Archivos Excel", "*.xlsx *.xlsm *.xls"), ("Todos los archivos", "*.*")]
        )
        if not ruta:
            return

        try:
            cantidad = self.stock_controller.importar_desde_excel(ruta)
            messagebox.showinfo("Exito", f"Se importaron {cantidad} productos correctamente")
            self.cargar_productos()
        except Exception as exc:
            messagebox.showerror("Error", f"No se pudo importar el archivo: {exc}")

    def generar_codigo_barras(self, producto):
        codigo = producto.codigo_barras or producto.codigo
        if not codigo:
            messagebox.showerror("Error", "El producto no tiene codigo ni codigo de barras")
            return
        try:
            bar_class = barcode.get_barcode_class('code128')
            bar = bar_class(codigo, writer=ImageWriter())
            buf = io.BytesIO()
            bar.write(buf)
            buf.seek(0)
            img = Image.open(buf)
            img_tk = ctk.CTkImage(img, size=(200, 80))

            ventana = ctk.CTkToplevel(self.app)
            ventana.title(f"Codigo de Barras - {producto.descripcion}")
            ventana.geometry("300x200")
            ventana.transient(self.app)
            ventana.grab_set()

            ctk.CTkLabel(ventana, text=producto.descripcion, font=("Arial", 12)).pack(pady=(10, 5))
            ctk.CTkLabel(ventana, text=f"Codigo: {codigo}", font=("Arial", 10)).pack()
            ctk.CTkLabel(ventana, image=img_tk, text="").pack(pady=10)
            ventana.image = img_tk
            ctk.CTkButton(ventana, text="Cerrar", command=ventana.destroy).pack(pady=10)
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo generar el codigo de barras: {e}")

    def ver_historial_stock(self, producto):
        ventana = ctk.CTkToplevel(self.app)
        ventana.title(f"Movimientos de Stock - {producto.descripcion}")
        ventana.geometry("600x400")
        ventana.transient(self.app)
        ventana.grab_set()

        movimientos = self.stock_controller.obtener_movimientos(producto_id=producto.id, limite=50)

        ctk.CTkLabel(ventana, text=f"Historial de movimientos - {producto.descripcion}",
                    font=("Arial", 14, "bold")).pack(pady=10)

        scroll = ctk.CTkScrollableFrame(ventana)
        scroll.pack(fill="both", expand=True, padx=10, pady=10)

        headers = ["Fecha", "Hora", "Tipo", "Cambio", "Stock Anterior", "Stock Nuevo", "Motivo"]
        h_frame = ctk.CTkFrame(scroll)
        h_frame.pack(fill="x")
        for h in headers:
            ctk.CTkLabel(h_frame, text=h, font=("Arial", 10, "bold")).pack(side="left", padx=3, expand=True)

        if not movimientos:
            ctk.CTkLabel(scroll, text="Sin movimientos registrados").pack(pady=20)
        else:
            for m in movimientos:
                r = ctk.CTkFrame(scroll)
                r.pack(fill="x", pady=1)
                color = "green" if m['tipo'] == 'entrada' else "red" if m['tipo'] == 'salida' else "orange"
                ctk.CTkLabel(r, text=m['fecha'], width=80).pack(side="left", padx=2)
                ctk.CTkLabel(r, text=m['hora'], width=60).pack(side="left", padx=2)
                ctk.CTkLabel(r, text=m['tipo'], width=50, text_color=color).pack(side="left", padx=2)
                ctk.CTkLabel(r, text=str(m['cantidad']), width=50).pack(side="left", padx=2)
                ctk.CTkLabel(r, text=str(m['stock_anterior']), width=60).pack(side="left", padx=2)
                ctk.CTkLabel(r, text=str(m['stock_nuevo']), width=60).pack(side="left", padx=2)
                motivo = (m['motivo'] or "")[:20]
                ctk.CTkLabel(r, text=motivo, width=100, anchor="w").pack(side="left", padx=2, expand=True)

        ctk.CTkButton(ventana, text="Cerrar", command=ventana.destroy).pack(pady=10)

    def _puede_gestionar_stock(self):
        if self.usuario.get('rol') == 'Administrador':
            return True
        permisos = self.usuario.get('permisos')
        try:
            permisos = json.loads(permisos) if isinstance(permisos, str) else permisos or []
        except Exception:
            permisos = []
        return 'gestionar_stock' in permisos

    def volver_caja(self):
        """Vuelve a la pantalla de caja."""
        # Importar CajaWindow aquí para evitar dependencia circular
        from views.caja import CajaWindow
        for widget in self.parent.winfo_children():
            widget.destroy()
        CajaWindow(self.parent, self.app, self.usuario)

    def ir_dashboard(self):
        from views.dashboard import DashboardWindow
        for widget in self.parent.winfo_children():
            widget.destroy()
        DashboardWindow(self.parent, self.app, self.usuario)

    def ir_ventas(self):
        from views.ventas import VentasWindow
        for widget in self.parent.winfo_children():
            widget.destroy()
        VentasWindow(self.parent, self.app, self.usuario)
