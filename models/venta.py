from datetime import datetime

class Venta:
    def __init__(self, id=None, fecha=None, hora=None, subtotal=0.0, total=0.0, 
                 detalles=None):
        self.id = id
        self.fecha = fecha or datetime.now().strftime("%Y-%m-%d")
        self.hora = hora or datetime.now().strftime("%H:%M:%S")
        self.subtotal = subtotal
        self.total = total
        self.detalles = detalles or []

    @classmethod
    def from_row(cls, row):
        return cls(
            id=row['id'],
            fecha=row['fecha'],
            hora=row['hora'],
            subtotal=row['subtotal'],
            total=row['total']
        )

    def agregar_detalle(self, detalle):
        self.detalles.append(detalle)
        self.subtotal += detalle.subtotal
        self.total = self.subtotal  # Por ahora sin impuestos

class DetalleVenta:
    def __init__(self, producto_id=None, descripcion="", cantidad=0, precio=0.0):
        self.producto_id = producto_id
        self.descripcion = descripcion
        self.cantidad = cantidad
        self.precio = precio
        self.subtotal = cantidad * precio