import sqlite3
from datetime import datetime

DB_NAME = "dermofarmacia.db"

def get_connection():
    return sqlite3.connect(DB_NAME)

def init_db():
    conn = get_connection()
    cursor = conn.cursor()
    
    # Tabla de Productos / Inventario
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS productos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            marca TEXT NOT NULL,
            nombre_producto TEXT NOT NULL,
            principio_activo TEXT NOT NULL,
            cantidad INTEGER DEFAULT 0,
            medida TEXT, -- ml, g, etc.
            fecha_vencimiento DATE NOT NULL,
            lote TEXT,
            fecha_registro TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Tabla de Pacientes / Clientes
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS pacientes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre_completo TEXT NOT NULL,
            telefono TEXT,
            correo TEXT,
            historial_medico TEXT,
            fecha_registro TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Tabla de Tratamientos (Consultas)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS tratamientos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            paciente_id INTEGER,
            fecha_tratamiento TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            diagnostico TEXT,
            notas_tratamiento TEXT,
            foto_antes TEXT,
            foto_despues TEXT,
            FOREIGN KEY(paciente_id) REFERENCES pacientes(id)
        )
    ''')
    
    # Asegurar que las columnas de fotos existan (migración simple)
    try:
        cursor.execute('ALTER TABLE tratamientos ADD COLUMN foto_antes TEXT')
        cursor.execute('ALTER TABLE tratamientos ADD COLUMN foto_despues TEXT')
    except sqlite3.OperationalError:
        pass # Las columnas ya existen
    
    # Tabla relacional Productos usados en Tratamientos
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS tratamiento_productos (
            tratamiento_id INTEGER,
            producto_id INTEGER,
            cantidad_usada REAL,
            FOREIGN KEY(tratamiento_id) REFERENCES tratamientos(id),
            FOREIGN KEY(producto_id) REFERENCES productos(id)
        )
    ''')
    
    conn.commit()
    conn.close()

def add_producto(marca, nombre, principio, cantidad, unidad, fecha_venc, lote):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO productos (marca, nombre_producto, principio_activo, cantidad, medida, fecha_vencimiento, lote)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    ''', (marca, nombre, principio, cantidad, unidad, fecha_venc, lote))
    conn.commit()
    conn.close()

def get_available_inventory():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT id, nombre_producto, cantidad, medida FROM productos WHERE cantidad > 0')
    rows = cursor.fetchall()
    conn.close()
    return [{'id': r[0], 'nombre': r[1], 'stock': r[2], 'unidad': r[3]} for r in rows]

def save_consultation(paciente_id, diagnostico, notas, productos_usados, foto_antes=None, foto_despues=None):
    """
    productos_usados: list of dicts {'id': 1, 'cantidad': 5.0}
    """
    conn = get_connection()
    cursor = conn.cursor()
    try:
        # 1. Insertar tratamiento
        cursor.execute('''
            INSERT INTO tratamientos (paciente_id, diagnostico, notas_tratamiento, foto_antes, foto_despues)
            VALUES (?, ?, ?, ?, ?)
        ''', (paciente_id, diagnostico, notas, foto_antes, foto_despues))
        tratamiento_id = cursor.lastrowid
        
        # 2. Vincular productos y descontar stock
        for p in productos_usados:
            # Registrar uso
            cursor.execute('''
                INSERT INTO tratamiento_productos (tratamiento_id, producto_id, cantidad_usada)
                VALUES (?, ?, ?)
            ''', (tratamiento_id, p['id'], p['cantidad']))
            
            # Descontar stock
            cursor.execute('''
                UPDATE productos SET cantidad = cantidad - ? WHERE id = ?
            ''', (p['cantidad'], p['id']))
            
        conn.commit()
        return True
    except Exception as e:
        conn.rollback()
        raise e
    finally:
        conn.close()

def get_productos_con_estado():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT nombre_producto, principio_activo, lote, fecha_vencimiento FROM productos ORDER BY fecha_vencimiento ASC')
    rows = cursor.fetchall()
    conn.close()
    
    productos = []
    hoy = datetime.now()
    for row in rows:
        nombre, principio, lote, vencimiento = row
        venc_dt = datetime.strptime(vencimiento, '%Y-%m-%d')
        dias_restantes = (venc_dt - hoy).days
        
        if dias_restantes < 0:
            estado = '🔴 Caducado'
        elif dias_restantes < 30:
            estado = '🟡 Alerta'
        else:
            estado = '🟢 Óptimo'
            
        productos.append({
            'producto': nombre,
            'activo': principio,
            'lote': lote,
            'vencimiento': vencimiento,
            'estado': estado
        })
    return productos

def get_kpis():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT fecha_vencimiento FROM productos')
    vencimientos = cursor.fetchall()
    conn.close()
    
    total = len(vencimientos)
    proximos = 0
    caducados = 0
    hoy = datetime.now()
    
    for (venc,) in vencimientos:
        venc_dt = datetime.strptime(venc, '%Y-%m-%d')
        dias_restantes = (venc_dt - hoy).days
        if dias_restantes < 0:
            caducados += 1
        elif dias_restantes < 30:
            proximos += 1
            
    return {
        'total': total,
        'proximos': proximos,
        'caducados': caducados
    }

def add_paciente(nombre, telefono, correo, historial):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO pacientes (nombre_completo, telefono, correo, historial_medico)
        VALUES (?, ?, ?, ?)
    ''', (nombre, telefono, correo, historial))
    conn.commit()
    conn.close()

def get_pacientes(filtro=''):
    conn = get_connection()
    cursor = conn.cursor()
    if filtro:
        cursor.execute(
            'SELECT id, nombre_completo, telefono, correo, historial_medico, fecha_registro FROM pacientes WHERE nombre_completo LIKE ?',
            (f'%{filtro}%',)
        )
    else:
        cursor.execute('SELECT id, nombre_completo, telefono, correo, historial_medico, fecha_registro FROM pacientes')
    rows = cursor.fetchall()
    conn.close()
    
    return [
        {'id': r[0], 'nombre': r[1], 'telefono': r[2], 'correo': r[3], 'historial': r[4], 'registro': r[5]}
        for r in rows
    ]

def get_historial_paciente(paciente_id):
    conn = get_connection()
    cursor = conn.cursor()
    
    # Obtener tratamientos
    cursor.execute('''
        SELECT id, fecha_tratamiento, diagnostico, notas_tratamiento, foto_antes, foto_despues 
        FROM tratamientos 
        WHERE paciente_id = ? 
        ORDER BY fecha_tratamiento DESC
    ''', (paciente_id,))
    
    tratamientos = []
    rows = cursor.fetchall()
    
    for r in rows:
        t_id = r[0]
        # Obtener productos para este tratamiento
        cursor.execute('''
            SELECT p.nombre_producto, tp.cantidad_usada, p.medida
            FROM tratamiento_productos tp
            JOIN productos p ON tp.producto_id = p.id
            WHERE tp.tratamiento_id = ?
        ''', (t_id,))
        productos = [{'nombre': rp[0], 'cantidad': rp[1], 'unidad': rp[2]} for rp in cursor.fetchall()]
        
        tratamientos.append({
            'id': t_id,
            'fecha': r[1],
            'diagnostico': r[2],
            'notas': r[3],
            'foto_antes': r[4],
            'foto_despues': r[5],
            'productos': productos
        })
        
    conn.close()
    return tratamientos

if __name__ == "__main__":
    init_db()
    print("Base de datos inicializada correctamente.")
