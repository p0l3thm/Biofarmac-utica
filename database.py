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
            FOREIGN KEY(paciente_id) REFERENCES pacientes(id)
        )
    ''')
    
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

if __name__ == "__main__":
    init_db()
    print("Base de datos inicializada correctamente.")
