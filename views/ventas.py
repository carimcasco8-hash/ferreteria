import csv
import json
import sqlite3
from datetime import datetime

import customtkinter as ctk
from tkinter import filedialog, messagebox
from tkcalendar import DateEntry

from database.database import Database
from models.venta import Venta


class VentasWindow:
    def __init__(self, parent, app, usuario):
        self.parent = parent
        self.app = app
        self.usuario = usuario
        self.db = Database()
        self.ventas = []
        self.pagina_actual = 0
        self.por_pagina = 25
        self.filtros_activos = None

        # Frame principal
        self.frame = ctk.CTkFrame(self.parent, corner_radius=10)
        self.frame.pack(fill="both", expand=True, padx=10, pady=10)

        # Barra superior
        self._crear_barra_superior()

        # Panel de filtros
        self._crear_panel_filtros()

        # Tabla de ventas
        self._crear_tabla_ventas()

        # Panel de paginación
        self._crear_paginacion()

        # Cargar ventas
        self.cargar_ventas()

    def _crear_barra_superior(self):
        """Barra superior con título y acciones."""
        barra = ctk.CTkFrame(self.frame, height=40, corner_radius=5)
        barra.pack(fill="x", padx=10, pady=(10, 5))

        titulo = ctk.CTkLabel(barra, text="Historial de Ventas", font=("Arial", 18, "bold"))
        titulo.pack(side="left", padx=10)

        self.resumen_var = ctk.StringVar(value="")
        resumen = ctk.CTkLabel(barra, textvariable=self.resumen_var, text_color="gray")
        resumen.pack(side="left", padx=10)

        btn_exportar = ctk.CTkButton(barra, text="📤 Exportar CSV", command=self.exportar_ventas, width=120)
        btn_exportar.pack(side="right", padx=5)

        btn_volver = ctk.CTkButton(barra, text="⬅ Volver a Caja", command=self.volver_caja, width=120)
        btn_volver.pack(side="right", padx=5)

    def _crear_panel_filtros(self):
        """Panel con filtros avanzados para ventas."""
        frame_filtros = ctk.CTkFrame(self.frame)
        frame_filtros.pack(fill="x", padx=10, pady=10)

        self.id_var = ctk.StringVar()
        self.fecha_inicio_var = ctk.StringVar()
        self.fecha_fin_var = ctk.StringVar()
        self.hora_inicio_var = ctk.StringVar()
        self.hora_fin_var = ctk.StringVar()
        self.total_min_var = ctk.StringVar()
        self.total_max_var = ctk.StringVar()
        self.producto_var = ctk.StringVar()
        self.categoria_var = ctk.StringVar()

        row1 = ctk.CTkFrame(frame_filtros)
        row1.pack(fill="x", pady=3)
        ctk.CTkLabel(row1, text="ID:").pack(side="left", padx=5)
        ctk.CTkEntry(row1, textvariable=self.id_var, placeholder_text="ID venta", width=80).pack(side="left", padx=5)

        ctk.CTkLabel(row1, text="Desde:").pack(side="left", padx=5)
        self._crear_selector_fecha(row1, self.fecha_inicio_var)

        ctk.CTkLabel(row1, text="Hasta:").pack(side="left", padx=5)
        self._crear_selector_fecha(row1, self.fecha_fin_var)

        row2 = ctk.CTkFrame(frame_filtros)
        row2.pack(fill="x", pady=3)
        ctk.CTkLabel(row2, text="Hora desde:").pack(side="left", padx=5)
        ctk.CTkEntry(row2, textvariable=self.hora_inicio_var, placeholder_text="HH:MM:SS", width=100).pack(side="left", padx=5)

        ctk.CTkLabel(row2, text="Hora hasta:").pack(side="left", padx=5)
        ctk.CTkEntry(row2, textvariable=self.hora_fin_var, placeholder_text="HH:MM:SS", width=100).pack(side="left", padx=5)

        ctk.CTkLabel(row2, text="Total mín:").pack(side="left", padx=5)
        ctk.CTkEntry(row2, textvariable=self.total_min_var, placeholder_text="0", width=80).pack(side="left", padx=5)

        ctk.CTkLabel(row2, text="Total máx:").pack(side="left", padx=5)
        ctk.CTkEntry(row2, textvariable=self.total_max_var, placeholder_text="0", width=80).pack(side="left", padx=5)

        row3 = ctk.CTkFrame(frame_filtros)
        row3.pack(fill="x", pady=3)
        ctk.CTkLabel(row3, text="Producto:").pack(side="left", padx=5)
        ctk.CTkEntry(row3, textvariable=self.producto_var, placeholder_text="Código o descripción", width=180).pack(side="left", padx=5)

        ctk.CTkLabel(row3, text="Categoría:").pack(side="left", padx=5)
        ctk.CTkEntry(row3, textvariable=self.categoria_var, placeholder_text="Categoría", width=140).pack(side="left", padx=5)

        btn_filtrar = ctk.CTkButton(frame_filtros, text="Filtrar", command=self.filtrar_ventas, width=80)
        btn_filtrar.pack(side="left", padx=5, pady=8)

        btn_limpiar_filtro = ctk.CTkButton(frame_filtros, text="Limpiar filtros", command=self.limpiar_filtros, width=110)
        btn_limpiar_filtro.pack(side="left", padx=5, pady=8)

        btn_recargar = ctk.CTkButton(frame_filtros, text="🔄 Recargar", command=self.cargar_ventas, width=80)
        btn_recargar.pack(side="right", padx=5, pady=8)

    def _crear_selector_fecha(self, parent, variable):
        def on_date_selected(event=None):
            try:
                fecha = date_picker.get_date()
                variable.set(fecha.strftime("%Y-%m-%d"))
            except Exception:
                pass

        def limpiar_fecha():
            variable.set("")
            date_picker.set_date(datetime.now())

        frame = ctk.CTkFrame(parent)
        frame.pack(side="left", padx=(5, 2))

        date_picker = DateEntry(
            frame,
            textvariable=variable,
            date_pattern="yyyy-mm-dd",
            width=12,
            font=("Arial", 10),
            background="#2b2b2b",
            foreground="white",
            fieldbackground="#3b3b3b",
            borderwidth=0,
            arrowcolor="white"
        )
        date_picker.pack(side="left")
        date_picker.bind("<<DateEntrySelected>>", on_date_selected)

        btn_limpiar = ctk.CTkButton(frame, text="X", width=20, command=limpiar_fecha,
                                    fg_color="red", hover_color="#8B0000")
        btn_limpiar.pack(side="left", padx=(2, 0))

        try:
            date_picker.dropdown = ctk.CTkToplevel if hasattr(ctk, 'CTkToplevel') else None
        except Exception:
            pass

    def _parsear_fecha(self, valor):
        try:
            return datetime.strptime(valor, "%Y-%m-%d") if valor else None
        except ValueError:
            return None

    def _crear_tabla_ventas(self):
        """Tabla de ventas con scroll."""
        frame_tabla = ctk.CTkFrame(self.frame)
        frame_tabla.pack(fill="both", expand=True, padx=10, pady=10)

        headers = ["ID", "Fecha", "Hora", "Total", "Acciones"]
        for i, header in enumerate(headers):
            label = ctk.CTkLabel(frame_tabla, text=header, font=("Arial", 12, "bold"))
            label.grid(row=0, column=i, padx=5, pady=5, sticky="w")
            if i == len(headers) - 1:
                label.grid_configure(sticky="e")
            else:
                label.grid_configure(sticky="w")

        self.scrollable_frame = ctk.CTkScrollableFrame(frame_tabla)
        self.scrollable_frame.grid(row=1, column=0, columnspan=len(headers), sticky="nsew", pady=5)

        frame_tabla.grid_columnconfigure(0, weight=1)
        frame_tabla.grid_columnconfigure(1, weight=2)
        frame_tabla.grid_columnconfigure(2, weight=1)
        frame_tabla.grid_columnconfigure(3, weight=1)
        frame_tabla.grid_columnconfigure(4, weight=1)
        frame_tabla.grid_rowconfigure(1, weight=1)

    def _crear_paginacion(self):
        """Crea la barra de paginación."""
        frame_pag = ctk.CTkFrame(self.frame)
        frame_pag.pack(fill="x", padx=10, pady=(0, 10))

        self.btn_anterior = ctk.CTkButton(frame_pag, text="Anterior", command=self.pagina_anterior, width=100)
        self.btn_anterior.pack(side="left", padx=5)

        self.label_pagina = ctk.CTkLabel(frame_pag, text="Pagina 1", font=("Arial", 12))
        self.label_pagina.pack(side="left", padx=10)

        self.btn_siguiente = ctk.CTkButton(frame_pag, text="Siguiente", command=self.pagina_siguiente, width=100)
        self.btn_siguiente.pack(side="left", padx=5)

        ctk.CTkLabel(frame_pag, text=f"({self.por_pagina} por pagina)", font=("Arial", 10)).pack(side="left", padx=10)

    def pagina_anterior(self):
        if self.pagina_actual > 0:
            self.pagina_actual -= 1
            self.cargar_ventas(self.filtros_activos)

    def pagina_siguiente(self):
        self.pagina_actual += 1
        self.cargar_ventas(self.filtros_activos)

    def cargar_ventas(self, filtros=None):
        """Carga las ventas desde la base de datos aplicando filtros opcionales."""
        for widget in self.scrollable_frame.winfo_children():
            widget.destroy()

        self.filtros_activos = filtros
        filtros = filtros or {}
        offset = self.pagina_actual * self.por_pagina

        query_count = """
            SELECT COUNT(DISTINCT v.id) as total
            FROM ventas v
            LEFT JOIN detalle_venta dv ON dv.venta_id = v.id
            LEFT JOIN productos p ON p.id = dv.producto_id
            WHERE 1=1
        """
        query = """
            SELECT DISTINCT v.*
            FROM ventas v
            LEFT JOIN detalle_venta dv ON dv.venta_id = v.id
            LEFT JOIN productos p ON p.id = dv.producto_id
            WHERE 1=1
        """
        params = []

        if filtros.get("id"):
            cond = " AND v.id = ?"
            query += cond
            query_count += cond
            params.append(int(filtros["id"]))

        if filtros.get("fecha_inicio"):
            cond = " AND v.fecha >= ?"
            query += cond
            query_count += cond
            params.append(filtros["fecha_inicio"])

        if filtros.get("fecha_fin"):
            cond = " AND v.fecha <= ?"
            query += cond
            query_count += cond
            params.append(filtros["fecha_fin"])

        if filtros.get("hora_inicio"):
            cond = " AND v.hora >= ?"
            query += cond
            query_count += cond
            params.append(filtros["hora_inicio"])

        if filtros.get("hora_fin"):
            cond = " AND v.hora <= ?"
            query += cond
            query_count += cond
            params.append(filtros["hora_fin"])

        if filtros.get("total_min") not in (None, ""):
            cond = " AND v.total >= ?"
            query += cond
            query_count += cond
            params.append(float(filtros["total_min"]))

        if filtros.get("total_max") not in (None, ""):
            cond = " AND v.total <= ?"
            query += cond
            query_count += cond
            params.append(float(filtros["total_max"]))

        if filtros.get("producto"):
            like_text = f"%{filtros['producto']}%"
            cond = " AND (dv.descripcion LIKE ? OR p.descripcion LIKE ? OR p.codigo LIKE ? OR p.codigo_barras LIKE ?)"
            query += cond
            query_count += cond
            params.extend([like_text, like_text, like_text, like_text])

        if filtros.get("categoria"):
            cond = " AND p.categoria LIKE ?"
            query += cond
            query_count += cond
            params.append(f"%{filtros['categoria']}%")

        # Contar total para paginación
        count_params = tuple(params[:]) if params else ()
        total_registros = self.db.execute_query(query_count, count_params)[0]['total'] or 0
        total_paginas = max(1, (total_registros + self.por_pagina - 1) // self.por_pagina)

        query += " ORDER BY v.fecha DESC, v.hora DESC LIMIT ? OFFSET ?"
        params.extend([self.por_pagina, offset])

        resultados = self.db.execute_query(query, tuple(params) if params else ())
        self.ventas = [Venta.from_row(row) for row in resultados]

        for i, venta in enumerate(self.ventas):
            self._agregar_fila_venta(i, venta)

        if not self.ventas:
            label = ctk.CTkLabel(self.scrollable_frame, text="No hay ventas registradas", font=("Arial", 14))
            label.pack(pady=20)

        total = sum(venta.total for venta in self.ventas)
        self.resumen_var.set(f"{len(self.ventas)} ventas • Total ${total:.2f} ({total_registros} totales)")

        self.label_pagina.configure(text=f"Pagina {self.pagina_actual + 1} de {total_paginas}")
        self.btn_anterior.configure(state="normal" if self.pagina_actual > 0 else "disabled")
        self.btn_siguiente.configure(state="normal" if self.pagina_actual + 1 < total_paginas else "disabled")

    def _agregar_fila_venta(self, index, venta):
        """Agrega una fila de venta en la tabla."""
        label_id = ctk.CTkLabel(self.scrollable_frame, text=str(venta.id))
        label_id.grid(row=index, column=0, padx=5, pady=2, sticky="w")

        label_fecha = ctk.CTkLabel(self.scrollable_frame, text=venta.fecha)
        label_fecha.grid(row=index, column=1, padx=5, pady=2, sticky="w")

        label_hora = ctk.CTkLabel(self.scrollable_frame, text=venta.hora)
        label_hora.grid(row=index, column=2, padx=5, pady=2, sticky="w")

        label_total = ctk.CTkLabel(self.scrollable_frame, text=f"${venta.total:.2f}")
        label_total.grid(row=index, column=3, padx=5, pady=2, sticky="w")

        frame_acciones = ctk.CTkFrame(self.scrollable_frame)
        frame_acciones.grid(row=index, column=4, padx=5, pady=2)

        btn_ver = ctk.CTkButton(frame_acciones, text="🔍 Detalle", width=60, command=lambda v=venta: self.ver_detalle(v))
        btn_ver.pack(side="left", padx=2)

        btn_reimprimir = ctk.CTkButton(frame_acciones, text="🖨️ Reimprimir", width=80, command=lambda v=venta: self.reimprimir_ticket(v))
        btn_reimprimir.pack(side="left", padx=2)

        if self.usuario.get('rol') == 'Administrador' or self.usuario.get('permisos') and 'gestionar_ventas' in (json.loads(self.usuario['permisos']) if isinstance(self.usuario['permisos'], str) else self.usuario['permisos']):
            btn_eliminar = ctk.CTkButton(frame_acciones, text="🗑️", width=30, fg_color="red", hover_color="#8B0000", command=lambda v=venta: self.eliminar_venta(v))
            btn_eliminar.pack(side="left", padx=2)

    def filtrar_ventas(self):
        """Filtra ventas por los criterios ingresados."""
        filtros = {
            "id": self.id_var.get().strip(),
            "fecha_inicio": self.fecha_inicio_var.get().strip(),
            "fecha_fin": self.fecha_fin_var.get().strip(),
            "hora_inicio": self.hora_inicio_var.get().strip(),
            "hora_fin": self.hora_fin_var.get().strip(),
            "total_min": self.total_min_var.get().strip(),
            "total_max": self.total_max_var.get().strip(),
            "producto": self.producto_var.get().strip(),
            "categoria": self.categoria_var.get().strip(),
        }

        if filtros["id"] and not filtros["id"].isdigit():
            messagebox.showerror("Error", "El ID debe ser un número entero")
            return

        for campo in ["fecha_inicio", "fecha_fin"]:
            if filtros[campo]:
                try:
                    datetime.strptime(filtros[campo], "%Y-%m-%d")
                except ValueError:
                    messagebox.showerror("Error", f"Formato de fecha inválido en {campo}. Use YYYY-MM-DD")
                    return

        for campo in ["hora_inicio", "hora_fin"]:
            if filtros[campo]:
                try:
                    datetime.strptime(filtros[campo], "%H:%M:%S")
                except ValueError:
                    messagebox.showerror("Error", f"Formato de hora inválido en {campo}. Use HH:MM:SS")
                    return

        for campo in ["total_min", "total_max"]:
            if filtros[campo]:
                try:
                    float(filtros[campo])
                except ValueError:
                    messagebox.showerror("Error", f"El valor de {campo} debe ser numérico")
                    return

        if not any(filtros.values()):
            messagebox.showwarning("Advertencia", "Ingrese al menos un filtro para buscar ventas")
            return

        self.pagina_actual = 0
        self.cargar_ventas(filtros)

    def limpiar_filtros(self):
        self.id_var.set("")
        self.fecha_inicio_var.set("")
        self.fecha_fin_var.set("")
        self.hora_inicio_var.set("")
        self.hora_fin_var.set("")
        self.total_min_var.set("")
        self.total_max_var.set("")
        self.producto_var.set("")
        self.categoria_var.set("")
        self.pagina_actual = 0
        self.cargar_ventas()

    def ver_detalle(self, venta):
        """Muestra el detalle de una venta en una ventana emergente."""
        query = """
            SELECT * FROM detalle_venta WHERE venta_id = ?
        """
        detalles = self.db.execute_query(query, (venta.id,))

        detalle_win = ctk.CTkToplevel(self.app)
        detalle_win.title(f"Detalle de Venta #{venta.id}")
        detalle_win.geometry("500x400")
        detalle_win.transient(self.app)
        detalle_win.grab_set()

        detalle_win.update_idletasks()
        x = (detalle_win.winfo_screenwidth() // 2) - 250
        y = (detalle_win.winfo_screenheight() // 2) - 200
        detalle_win.geometry(f"500x400+{x}+{y}")

        ctk.CTkLabel(detalle_win, text=f"Venta #{venta.id}", font=("Arial", 16, "bold")).pack(pady=10)
        ctk.CTkLabel(detalle_win, text=f"Fecha: {venta.fecha} - Hora: {venta.hora}").pack()
        ctk.CTkLabel(detalle_win, text=f"Total: ${venta.total:.2f}").pack(pady=5)

        ctk.CTkFrame(detalle_win, height=2, fg_color="gray").pack(fill="x", padx=20, pady=10)

        frame_lista = ctk.CTkScrollableFrame(detalle_win)
        frame_lista.pack(fill="both", expand=True, padx=20, pady=10)

        for detalle in detalles:
            desc = detalle['descripcion']
            cant = detalle['cantidad']
            precio = detalle['precio']
            subtotal = detalle['subtotal']
            texto = f"{cant} x {desc} - ${precio:.2f} c/u = ${subtotal:.2f}"
            ctk.CTkLabel(frame_lista, text=texto, anchor="w").pack(fill="x", pady=2)

        btn_cerrar = ctk.CTkButton(detalle_win, text="Cerrar", command=detalle_win.destroy, width=100)
        btn_cerrar.pack(pady=10)

    def reimprimir_ticket(self, venta):
        """Reimprime el ticket de una venta existente."""
        try:
            query_venta = "SELECT * FROM ventas WHERE id = ?"
            venta_data = self.db.execute_query(query_venta, (venta.id,))
            if not venta_data:
                messagebox.showerror("Error", "Venta no encontrada")
                return
            venta_row = venta_data[0]

            query_detalles = "SELECT * FROM detalle_venta WHERE venta_id = ?"
            detalles = self.db.execute_query(query_detalles, (venta.id,))

            config = self.db.execute_query("SELECT * FROM configuracion WHERE id = 1")
            config = config[0] if config else None
            if isinstance(config, sqlite3.Row):
                config = {key: config[key] for key in config.keys()}

            from controllers.caja_controller import CajaController
            controller = CajaController()
            ticket = controller._generar_texto_ticket(venta_row, detalles, config)
            self.mostrar_ticket_preview(ticket)
        except Exception as e:
            messagebox.showerror("Error", f"Error al reimprimir: {str(e)}")

    def exportar_ventas(self):
        """Exporta las ventas visibles en CSV."""
        if not self.ventas:
            messagebox.showwarning("Advertencia", "No hay ventas para exportar")
            return

        ruta = filedialog.asksaveasfilename(
            title="Exportar ventas a CSV",
            defaultextension=".csv",
            filetypes=[("Archivos CSV", "*.csv")]
        )
        if not ruta:
            return

        try:
            with open(ruta, "w", newline="", encoding="utf-8") as archivo:
                escritor = csv.writer(archivo)
                escritor.writerow(["ID", "Fecha", "Hora", "Subtotal", "Total"])
                for venta in self.ventas:
                    escritor.writerow([venta.id, venta.fecha, venta.hora, f"{venta.subtotal:.2f}", f"{venta.total:.2f}"])
            messagebox.showinfo("Éxito", f"Ventas exportadas correctamente en:\n{ruta}")
        except Exception as e:
            messagebox.showerror("Error", f"Error al exportar ventas: {str(e)}")

    def mostrar_ticket_preview(self, ticket_text):
        """Muestra una vista previa del ticket."""
        ventana = ctk.CTkToplevel(self.app)
        ventana.title("Ticket")
        ventana.geometry("400x500")
        ventana.transient(self.app)

        text_widget = ctk.CTkTextbox(ventana, font=("Courier", 10))
        text_widget.pack(fill="both", expand=True, padx=10, pady=10)
        text_widget.insert("1.0", ticket_text)
        text_widget.configure(state="disabled")

        btn_cerrar = ctk.CTkButton(ventana, text="Cerrar", command=ventana.destroy)
        btn_cerrar.pack(pady=10)

    def eliminar_venta(self, venta):
        """Elimina una venta (solo administrador)."""
        if self.usuario['rol'] != 'Administrador':
            messagebox.showerror("Error", "No tienes permisos para eliminar ventas")
            return

        if not messagebox.askyesno("Confirmar", f"¿Seguro que deseas eliminar la venta #{venta.id}?\nEsta acción no se puede deshacer."):
            return

        try:
            query = "DELETE FROM ventas WHERE id = ?"
            self.db.execute_query(query, (venta.id,), commit=True)
            messagebox.showinfo("Éxito", f"Venta #{venta.id} eliminada correctamente")
            self.cargar_ventas()
        except Exception as e:
            messagebox.showerror("Error", f"Error al eliminar: {str(e)}")

    def volver_caja(self):
        """Vuelve a la pantalla de caja."""
        from views.caja import CajaWindow
        for widget in self.parent.winfo_children():
            widget.destroy()
        CajaWindow(self.parent, self.app, self.usuario)
