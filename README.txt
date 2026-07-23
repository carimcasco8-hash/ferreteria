Sistema de ventas y stock para ferretería
======================================

Características principales
- Caja de ventas con generación de tickets e impresión.
- Artículos libres (sin registro en BD).
- Precio mayorista automático según cantidad.
- Historial de ventas con filtros avanzados (ID, fecha, hora, rango de total, producto, categoría) y paginación.
- Dashboard con gráfico de tendencias, top productos más vendidos y resumen del día.
- Control de stock con búsqueda rápida, ajuste manual con concepto, e historial de movimientos.
- Importación de productos desde archivos Excel (.xlsx/.xlsm/.xls).
- Gestión de usuarios con roles y permisos.
- Configuración del comercio (nombre, dirección, contacto, pie de ticket).
- Selección de impresora para tickets.
- Generación de códigos de barras.
- Backup automático de la base de datos.
- Inicio automático en pantalla completa (F11 para alternar).

Requisitos
- Python 3.10+
- Paquetes listados en requirements.txt

Instalación
1. Crear y activar un entorno virtual.
2. Instalar dependencias:
   pip install -r requirements.txt
3. Ejecutar la aplicación:
   python main.py

Compilar a ejecutable
   python -m PyInstaller erp.spec

Notas importantes
- El sistema guarda los datos en datos.db (se crea automáticamente al iniciar).
- Los backups se guardan en la carpeta backups/ (se conservan los últimos 10).
- La importación desde Excel espera columnas como: codigo, descripcion, categoria, costo, precio, precio_mayorista, cantidad_mayorista, stock, stock_minimo.
- Atajos de teclado: F11 (pantalla completa), Ctrl+Enter (cobrar), F5 (recargar), Ctrl+Q (salir).
- El usuario por defecto es admin con contraseña admin123.
