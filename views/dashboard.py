import customtkinter as ctk
from tkinter import ttk
from controllers.dashboard_controller import DashboardController
from datetime import datetime
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure

class DashboardWindow:
    def __init__(self, parent, app, usuario):
        self.parent = parent
        self.app = app
        self.usuario = usuario
        self.controller = DashboardController()

        self.frame = ctk.CTkFrame(self.parent, corner_radius=10)
        self.frame.pack(fill="both", expand=True, padx=10, pady=10)

        self._crear_barra_superior()
        self._crear_contenido()
        self.actualizar_dashboard()

    def _crear_barra_superior(self):
        barra = ctk.CTkFrame(self.frame, height=40, corner_radius=5)
        barra.pack(fill="x", padx=10, pady=(10, 5))

        titulo = ctk.CTkLabel(barra, text="Dashboard", font=("Arial", 18, "bold"))
        titulo.pack(side="left", padx=10)

        btn_volver = ctk.CTkButton(barra, text="Volver a Caja", command=self.volver_caja, width=120)
        btn_volver.pack(side="right", padx=5)

        btn_actualizar = ctk.CTkButton(barra, text="Actualizar", command=self.actualizar_dashboard, width=120)
        btn_actualizar.pack(side="right", padx=5)

    def _crear_contenido(self):
        panel_principal = ctk.CTkFrame(self.frame)
        panel_principal.pack(fill="both", expand=True, padx=10, pady=10)

        panel_principal.grid_columnconfigure(0, weight=2)
        panel_principal.grid_columnconfigure(1, weight=1)
        panel_principal.grid_rowconfigure(0, weight=1)
        panel_principal.grid_rowconfigure(1, weight=1)

        self.frame_tarjetas = ctk.CTkFrame(panel_principal)
        self.frame_tarjetas.grid(row=0, column=0, padx=(0, 5), pady=(0, 5), sticky="nsew")
        for i in range(3):
            self.frame_tarjetas.grid_columnconfigure(i, weight=1, uniform="col")
        for i in range(2):
            self.frame_tarjetas.grid_rowconfigure(i, weight=1, uniform="row")

        self.tarjetas = {}
        datos_tarjetas = [
            ('ventas_dia', 'Ventas del dia', '$0.00'),
            ('cantidad_ventas', 'Cantidad de ventas', '0'),
            ('unidades_vendidas', 'Productos vendidos', '0'),
            ('productos_bajo_stock', 'Productos con poco stock', '0'),
            ('ganancia_estimada', 'Ganancia estimada', '$0.00'),
            ('fecha', 'Fecha', datetime.now().strftime("%d/%m/%Y"))
        ]
        for i, (key, titulo, valor) in enumerate(datos_tarjetas):
            row, col = divmod(i, 3)
            tarjeta = self._crear_tarjeta(self.frame_tarjetas, titulo, valor)
            tarjeta.grid(row=row, column=col, padx=5, pady=5, sticky="nsew")
            self.tarjetas[key] = tarjeta

        self.frame_top = ctk.CTkFrame(panel_principal)
        self.frame_top.grid(row=0, rowspan=2, column=1, padx=(5, 0), pady=(0, 5), sticky="nsew")

        ctk.CTkLabel(self.frame_top, text="Productos mas vendidos (30 dias)", font=("Arial", 14, "bold")).pack(anchor="w", padx=10, pady=(10, 5))

        self.top_tree_frame = ctk.CTkFrame(self.frame_top)
        self.top_tree_frame.pack(fill="both", expand=True, padx=10, pady=(0, 10))

        self.frame_grafico = ctk.CTkFrame(panel_principal)
        self.frame_grafico.grid(row=1, column=0, padx=(0, 5), pady=(5, 0), sticky="nsew")

        ctk.CTkLabel(self.frame_grafico, text="Tendencia de ventas (7 dias)", font=("Arial", 14, "bold")).pack(anchor="w", padx=10, pady=(10, 5))

        fig = Figure(figsize=(5, 2.5), dpi=80, facecolor='#2b2b2b')
        self.ax = fig.add_subplot(111)
        self.ax.set_facecolor('#333333')
        self.ax.tick_params(colors='white', labelsize=8)
        self.ax.spines['bottom'].set_color('#555555')
        self.ax.spines['top'].set_color('#555555')
        self.ax.spines['left'].set_color('#555555')
        self.ax.spines['right'].set_color('#555555')
        self.ax.xaxis.label.set_color('white')
        self.ax.yaxis.label.set_color('white')
        self.ax.title.set_color('white')

        self.canvas = FigureCanvasTkAgg(fig, master=self.frame_grafico)
        self.canvas.get_tk_widget().pack(fill="both", expand=True, padx=10, pady=(0, 10))

    def _crear_tarjeta(self, parent, titulo, valor_defecto):
        frame = ctk.CTkFrame(parent, corner_radius=10, fg_color=("gray75", "gray25"))
        frame.grid_columnconfigure(0, weight=1)
        frame.grid_rowconfigure(0, weight=0)
        frame.grid_rowconfigure(1, weight=1)

        label_titulo = ctk.CTkLabel(frame, text=titulo, font=("Arial", 12), anchor="center")
        label_titulo.grid(row=0, column=0, pady=(10, 5), sticky="ew")

        label_valor = ctk.CTkLabel(frame, text=valor_defecto, font=("Arial", 20, "bold"), anchor="center")
        label_valor.grid(row=1, column=0, pady=(0, 10), sticky="ew")

        frame.label_valor = label_valor
        return frame

    def actualizar_dashboard(self):
        datos = self.controller.obtener_resumen_dia()

        self.tarjetas['ventas_dia'].label_valor.configure(text=f"${datos['ventas_dia']:,.2f}")
        self.tarjetas['cantidad_ventas'].label_valor.configure(text=str(datos['cantidad_ventas']))
        self.tarjetas['unidades_vendidas'].label_valor.configure(text=str(datos['unidades_vendidas']))
        self.tarjetas['productos_bajo_stock'].label_valor.configure(text=str(datos['productos_bajo_stock']))
        self.tarjetas['ganancia_estimada'].label_valor.configure(text=f"${datos['ganancia_estimada']:,.2f}")

        if datos['productos_bajo_stock'] > 0:
            self.tarjetas['productos_bajo_stock'].label_valor.configure(text_color="red")
        else:
            self.tarjetas['productos_bajo_stock'].label_valor.configure(text_color="green")

        self.tarjetas['fecha'].label_valor.configure(text=datetime.now().strftime("%d/%m/%Y"))

        self._actualizar_grafico()
        self._actualizar_top_productos()

    def _actualizar_grafico(self):
        datos = self.controller.obtener_ventas_ultimos_dias(7)
        self.ax.clear()

        fechas = [d['fecha'][-5:] for d in datos]
        totales = [d['total'] for d in datos]

        if fechas:
            bars = self.ax.bar(fechas, totales, color='#4CAF50', width=0.6)
            for bar, val in zip(bars, totales):
                self.ax.text(bar.get_x() + bar.get_width()/2, bar.get_height(),
                            f'${val:.0f}', ha='center', va='bottom', fontsize=7, color='white')
            self.ax.set_xticks(range(len(fechas)))
            self.ax.set_xticklabels(fechas, fontsize=7)
        else:
            self.ax.text(0.5, 0.5, 'Sin datos', transform=self.ax.transAxes,
                        ha='center', va='center', color='white', fontsize=10)

        self.ax.set_facecolor('#333333')
        self.ax.tick_params(colors='white', labelsize=8)
        self.ax.spines['bottom'].set_color('#555555')
        self.ax.spines['top'].set_color('#555555')
        self.ax.spines['left'].set_color('#555555')
        self.ax.spines['right'].set_color('#555555')
        self.canvas.draw()

    def _actualizar_top_productos(self):
        for widget in self.top_tree_frame.winfo_children():
            widget.destroy()

        productos = self.controller.obtener_top_productos(5)

        if not productos:
            ctk.CTkLabel(self.top_tree_frame, text="Sin datos de ventas", font=("Arial", 12)).pack(pady=20)
            return

        headers = ["#", "Producto", "Vendido", "Ingresos"]
        header_frame = ctk.CTkFrame(self.top_tree_frame)
        header_frame.pack(fill="x")
        for j, h in enumerate(headers):
            ctk.CTkLabel(header_frame, text=h, font=("Arial", 11, "bold")).pack(side="left", padx=4, expand=True)

        scroll = ctk.CTkScrollableFrame(self.top_tree_frame)
        scroll.pack(fill="both", expand=True)

        for i, p in enumerate(productos):
            row = ctk.CTkFrame(scroll)
            row.pack(fill="x", pady=1)
            ctk.CTkLabel(row, text=str(i+1), width=20).pack(side="left", padx=4)
            desc = p['descripcion']
            if len(desc) > 18:
                desc = desc[:16] + ".."
            ctk.CTkLabel(row, text=desc, width=100, anchor="w").pack(side="left", padx=4, expand=True)
            ctk.CTkLabel(row, text=str(p['total_vendido']), width=50).pack(side="left", padx=4)
            ctk.CTkLabel(row, text=f"${p['total_ingresos']:.0f}", width=60).pack(side="left", padx=4)

    def volver_caja(self):
        from views.caja import CajaWindow
        for widget in self.parent.winfo_children():
            widget.destroy()
        CajaWindow(self.parent, self.app, self.usuario)
