# Requerimientos del Sistema - DermoGestión Biofarmacéutica

Este documento detalla los requisitos técnicos, funcionales y no funcionales de la plataforma **DermoGestión**.

## 1. Requerimientos Funcionales (RF)
La aplicación permite la gestión integral de un gabinete de dermofarmacia a través de los siguientes módulos:

### 1.1. Gestión de Inventario Inteligente
- **RF-01**: Registro de productos con marca, principio activo, lote y fecha de vencimiento.
- **RF-02**: Cálculo automático del estado del stock: 🟢 Óptimo, 🟡 Alerta (vence < 30 días), 🔴 Caducado.
- **RF-03**: Dashboard con KPIs en tiempo real de productos totales y alertas.

### 1.2. Directorio de Pacientes
- **RF-04**: Registro de fichas de clientes con datos de contacto e historial médico inicial.
- **RF-05**: Búsqueda avanzada en tiempo real por nombre completo.

### 1.3. Consultas y Tratamientos
- **RF-06**: Registro de sesiones clínicas vinculadas a pacientes específicos.
- **RF-07**: **Descuento Automático de Stock**: Al registrar insumos usados en una consulta, el sistema actualiza el inventario global.
- **RF-08**: Seguimiento Visual: Carga y almacenamiento de fotografías de "Antes" y "Después" por cada sesión.

### 1.4. Evolución Clínica Visual
- **RF-09**: Línea de tiempo cronológica de las consultas de un paciente.
- **RF-10**: Comparador fotográfico side-by-side para evaluar resultados estéticos.

---

## 2. Requerimientos No Funcionales (RNF)
### 2.1. Rendimiento y Usabilidad
- **RNF-01**: Interfaz reactiva mediante WebSockets (NiceGUI) para actualizaciones sin recargar la página.
- **RNF-02**: Diseño Premium (Estilo Clínico) con soporte para Modo Oscuro dinámico.
- **RNF-03**: Tiempo de respuesta inferior a 200ms en búsquedas locales.

### 2.2. Seguridad y Persistencia
- **RNF-04**: Persistencia local mediante base de datos SQLite (ACID compliant).
- **RNF-05**: Almacenamiento organizado de archivos multimedia en estructura de directorios local (`static/uploads/`).

---

## 3. Especificaciones Técnicas
### 3.1. Stack Tecnológico
- **Lenguaje**: Python 3.9+
- **Frontend**: NiceGUI (basado en Quasar/Vue.js)
- **Backend**: Python standard library + SQLite3
- **Estilos**: TailwindCSS + CSS Custom Proprietary

### 3.2. Dependencias de Software
| Librería | Versión | Propósito |
| :--- | :--- | :--- |
| `nicegui` | >= 1.4.0 | Framework de UI y servidor web. |
| `sqlite3` | Estándar | Gestión de base de datos. |

### 3.3. Instalación
```bash
pip install nicegui
```
