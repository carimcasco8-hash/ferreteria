# models/usuario.py
class Usuario:
    def __init__(self, id, nombre, usuario, rol, activo):
        self.id = id
        self.nombre = nombre
        self.usuario = usuario
        self.rol = rol
        self.activo = activo

    @classmethod
    def from_row(cls, row):
        return cls(row['id'], row['nombre'], row['usuario'], row['rol'], row['activo'])