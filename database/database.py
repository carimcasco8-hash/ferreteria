import sqlite3
import os
import json
import shutil
import bcrypt
from datetime import datetime

class Database:
    """
    Clase singleton para manejar la conexión a la base de datos SQLite.
    """
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(Database, cls).__new__(cls)
            cls._instance._initialize()
        return cls._instance

    def _initialize(self):
        """Inicializa la conexión y crea las tablas si no existen."""
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        self.db_path = os.path.join(base_dir, 'datos.db')
        self.conn = None
        self.cursor = None
        self._connect()
        self._create_tables()

    def _connect(self):
        try:
            self.conn = sqlite3.connect(self.db_path)
            self.conn.row_factory = sqlite3.Row
            self.cursor = self.conn.cursor()
            self.cursor.execute("PRAGMA foreign_keys = ON")
        except sqlite3.Error as e:
            print(f"Error al conectar a la base de datos: {e}")
            raise

    def _create_tables(self):
        # Tabla productos
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS productos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                codigo TEXT UNIQUE NOT NULL,
                codigo_barras TEXT,
                descripcion TEXT NOT NULL,
                categoria TEXT,
                costo REAL DEFAULT 0,
                precio REAL DEFAULT 0,
                stock INTEGER DEFAULT 0,
                stock_minimo INTEGER DEFAULT 0,
                imagen TEXT
            )
        ''')

        # Tabla ventas (cabecera)
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS ventas (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                fecha TEXT NOT NULL,
                hora TEXT NOT NULL,
                subtotal REAL DEFAULT 0,
                total REAL DEFAULT 0
            )
        ''')

        # Tabla detalle_venta
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS detalle_venta (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                venta_id INTEGER NOT NULL,
                producto_id INTEGER,
                descripcion TEXT NOT NULL,
                cantidad INTEGER NOT NULL,
                precio REAL NOT NULL,
                subtotal REAL NOT NULL,
                FOREIGN KEY (venta_id) REFERENCES ventas(id) ON DELETE CASCADE,
                FOREIGN KEY (producto_id) REFERENCES productos(id) ON DELETE SET NULL
            )
        ''')

        # Tabla configuracion
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS configuracion (
                id INTEGER PRIMARY KEY CHECK (id = 1),
                nombre TEXT,
                direccion TEXT,
                telefono TEXT,
                instagram TEXT,
                facebook TEXT,
                logo TEXT,
                impresora TEXT DEFAULT '',
                ticket_footer TEXT DEFAULT ''
            )
        ''')
        # Agregar columnas faltantes si se actualiza una base de datos existente
        self.cursor.execute("PRAGMA table_info(configuracion)")
        columnas_config = [row[1] for row in self.cursor.fetchall()]
        if 'ticket_footer' not in columnas_config:
            self.cursor.execute("ALTER TABLE configuracion ADD COLUMN ticket_footer TEXT DEFAULT ''")

        # Insertar configuración por defecto
        self.cursor.execute("SELECT COUNT(*) FROM configuracion")
        if self.cursor.fetchone()[0] == 0:
            self.cursor.execute('''
                INSERT INTO configuracion (id, nombre, direccion, telefono, instagram, facebook, logo, impresora, ticket_footer)
                VALUES (1, 'Mi Tienda', 'Dirección', 'Teléfono', '@instagram', 'facebook', '', '', '')
            ''')

        # Tabla movimientos_stock (auditoría)
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS movimientos_stock (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                producto_id INTEGER NOT NULL,
                tipo TEXT NOT NULL CHECK(tipo IN ('entrada','salida','ajuste')),
                cantidad INTEGER NOT NULL,
                stock_anterior INTEGER NOT NULL,
                stock_nuevo INTEGER NOT NULL,
                motivo TEXT DEFAULT '',
                usuario TEXT DEFAULT '',
                fecha TEXT NOT NULL,
                hora TEXT NOT NULL,
                FOREIGN KEY (producto_id) REFERENCES productos(id) ON DELETE CASCADE
            )
        ''')

        # Agregar columnas de precio mayorista si no existen
        self.cursor.execute("PRAGMA table_info(productos)")
        columnas_prod = [row[1] for row in self.cursor.fetchall()]
        if 'precio_mayorista' not in columnas_prod:
            self.cursor.execute("ALTER TABLE productos ADD COLUMN precio_mayorista REAL DEFAULT 0")
        if 'cantidad_mayorista' not in columnas_prod:
            self.cursor.execute("ALTER TABLE productos ADD COLUMN cantidad_mayorista INTEGER DEFAULT 0")

        # Tabla usuarios
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS usuarios (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nombre TEXT NOT NULL,
                usuario TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL,
                rol TEXT NOT NULL,
                activo INTEGER DEFAULT 1,
                permisos TEXT DEFAULT ''
            )
        ''')
        # Agregar columna permisos si falta en DB existente
        self.cursor.execute("PRAGMA table_info(usuarios)")
        columnas = [row[1] for row in self.cursor.fetchall()]
        if 'permisos' not in columnas:
            self.cursor.execute("ALTER TABLE usuarios ADD COLUMN permisos TEXT DEFAULT ''")

        # Crear admin por defecto
        self.cursor.execute("SELECT COUNT(*) FROM usuarios WHERE usuario = 'admin'")
        if self.cursor.fetchone()[0] == 0:
            password_hash = bcrypt.hashpw("admin123".encode('utf-8'), bcrypt.gensalt())
            permisos_admin = json.dumps([
                "gestionar_productos",
                "gestionar_stock",
                "gestionar_ventas",
                "gestionar_usuarios",
                "gestionar_configuracion",
                "ver_dashboard"
            ])
            self.cursor.execute('''
                INSERT INTO usuarios (nombre, usuario, password, rol, activo, permisos)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', ("Administrador", "admin", password_hash, "Administrador", 1, permisos_admin))

        self.conn.commit()

    def execute_query(self, query, params=None, commit=False):
        try:
            if params is None:
                params = ()
            self.cursor.execute(query, params)
            if commit:
                self.conn.commit()
            if query.strip().upper().startswith('SELECT'):
                return self.cursor.fetchall()
            elif query.strip().upper().startswith('INSERT'):
                return self.cursor.lastrowid
            else:
                return self.cursor.rowcount
        except sqlite3.Error as e:
            print(f"Error en la consulta: {e}")
            self.conn.rollback()
            raise

    def get_last_insert_id(self):
        return self.cursor.lastrowid

    def get_usuario(self, usuario):
        query = "SELECT id, nombre, usuario, rol, activo, permisos FROM usuarios WHERE usuario = ?"
        result = self.execute_query(query, (usuario,))
        return result[0] if result else None

    def verificar_credenciales(self, usuario, password):
        query = "SELECT password FROM usuarios WHERE usuario = ? AND activo = 1"
        result = self.execute_query(query, (usuario,))
        if result:
            stored_hash = result[0]['password']
            if bcrypt.checkpw(password.encode('utf-8'), stored_hash):
                return self.get_usuario(usuario)
        return None

    def listar_usuarios(self, filtro=None):
        if filtro:
            filtro_like = f"%{filtro}%"
            query = "SELECT id, nombre, usuario, rol, activo, permisos FROM usuarios WHERE nombre LIKE ? OR usuario LIKE ? ORDER BY id"
            return self.execute_query(query, (filtro_like, filtro_like))
        query = "SELECT id, nombre, usuario, rol, activo, permisos FROM usuarios ORDER BY id"
        return self.execute_query(query)

    def get_usuario_por_id(self, usuario_id):
        query = "SELECT id, nombre, usuario, rol, activo FROM usuarios WHERE id = ?"
        result = self.execute_query(query, (usuario_id,))
        return result[0] if result else None

    def crear_usuario(self, nombre, usuario, password, rol, activo=1, permisos=None):
        password_hash = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())
        permisos_json = json.dumps(permisos or [])
        query = '''
            INSERT INTO usuarios (nombre, usuario, password, rol, activo, permisos)
            VALUES (?, ?, ?, ?, ?, ?)
        '''
        return self.execute_query(query, (nombre, usuario, password_hash, rol, activo, permisos_json), commit=True)

    def actualizar_usuario(self, usuario_id, nombre, usuario, rol, activo, permisos=None):
        permisos_json = json.dumps(permisos or [])
        query = "UPDATE usuarios SET nombre = ?, usuario = ?, rol = ?, activo = ?, permisos = ? WHERE id = ?"
        return self.execute_query(query, (nombre, usuario, rol, activo, permisos_json, usuario_id), commit=True)

    def cambiar_password(self, usuario_id, password):
        password_hash = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())
        query = "UPDATE usuarios SET password = ? WHERE id = ?"
        return self.execute_query(query, (password_hash, usuario_id), commit=True)

    def eliminar_usuario(self, usuario_id):
        query = "DELETE FROM usuarios WHERE id = ?"
        return self.execute_query(query, (usuario_id,), commit=True)

    def close(self):
        if self.conn:
            self.conn.close()

    @staticmethod
    def current_datetime():
        now = datetime.now()
        return now.strftime("%Y-%m-%d"), now.strftime("%H:%M:%S")

    # ---- Backup automático ----

    @staticmethod
    def crear_backup():
        """Crea un backup de la base de datos en la carpeta backups/."""
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        db_path = os.path.join(base_dir, 'datos.db')
        backup_dir = os.path.join(base_dir, 'backups')
        os.makedirs(backup_dir, exist_ok=True)
        fecha = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_path = os.path.join(backup_dir, f'datos_backup_{fecha}.db')
        try:
            shutil.copy2(db_path, backup_path)
            # Limpiar backups antiguos (conservar últimos 10)
            backups = sorted(
                [f for f in os.listdir(backup_dir) if f.startswith('datos_backup_')],
                reverse=True
            )
            for antiguo in backups[10:]:
                os.remove(os.path.join(backup_dir, antiguo))
            return backup_path
        except Exception as e:
            print(f"Error al crear backup: {e}")
            return None

    # ---- Stock movements ----

    def registrar_movimiento_stock(self, producto_id, tipo, cantidad, stock_anterior, stock_nuevo, motivo="", usuario=""):
        fecha, hora = self.current_datetime()
        query = """
            INSERT INTO movimientos_stock 
            (producto_id, tipo, cantidad, stock_anterior, stock_nuevo, motivo, usuario, fecha, hora)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """
        self.execute_query(query, (producto_id, tipo, cantidad, stock_anterior, stock_nuevo, motivo, usuario, fecha, hora), commit=True)

    def obtener_movimientos_stock(self, producto_id=None, limite=100, offset=0):
        query = """
            SELECT m.*, p.descripcion as producto_desc, p.codigo as producto_codigo
            FROM movimientos_stock m
            LEFT JOIN productos p ON m.producto_id = p.id
        """
        params = []
        if producto_id is not None:
            query += " WHERE m.producto_id = ?"
            params.append(producto_id)
        query += " ORDER BY m.fecha DESC, m.hora DESC LIMIT ? OFFSET ?"
        params.extend([limite, offset])
        return self.execute_query(query, tuple(params))
