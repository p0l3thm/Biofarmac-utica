# DermoGestión Biofarmacéutica 🧪✨

**Solución Integral para la Gestión Clínica y Trazabilidad en Dermofarmacia.**

DermoGestión es una plataforma diseñada para digitalizar gabinetes de cosmetología y dermofarmacia, permitiendo un control riguroso del inventario, expedientes de pacientes y la evolución visual de los tratamientos.

## 🚀 Guía de Inicio Rápido

### 1. Requisitos Previos
Asegúrese de tener **Python 3.9+** instalado en su sistema.

### 2. Instalación de Dependencias
Ejecute el siguiente comando para instalar el motor de la interfaz:
```bash
pip install nicegui
```

### 3. Ejecución
Inicie la aplicación ejecutando el script principal:
```bash
python main.py
```
Acceda a la plataforma desde su navegador en: **`http://localhost:8080`**

---

## 🛠️ Cómo Funciona el Programa

La aplicación se divide en cuatro módulos estratégicos interconectados:

### 📦 Gestión de Inventario Inteligente
- **Control de Stock**: Registro detallado de productos, marcas, principios activos y lotes.
- **Alertas Proactivas**: El sistema calcula automáticamente el estado de caducidad (🟢 Óptimo, 🟡 Vence en <30 días, 🔴 Caducado).
- **KPIs en Tiempo Real**: Un dashboard visual con el conteo de productos críticos para una reposición eficiente.

### 👥 Directorio de Pacientes
- **Fichas Digitales**: Registro completo de clientes con contacto e historial médico inicial.
- **Buscador Reactivo**: Encuentre pacientes instantáneamente escribiendo su nombre.

### 🩺 Módulo de Consultas y Tratamientos
- **Registro de Sesiones**: Capture diagnósticos y notas detalladas de cada visita.
- **Descuento de Insumos**: Al añadir productos a una consulta, el sistema **descuenta automáticamente** la cantidad usada del inventario global.
- **Trazabilidad Multimedia**: Suba fotos de "Antes" y "Después" directamente a la sesión.

### 📈 Línea de Tiempo de Evolución (Visual Timeline)
- **Historial Completo**: Visualice cronológicamente todas las intervenciones de un paciente.
- **Comparativo Fotográfico**: Revise las fotos de progreso lado a lado para evaluar el éxito del tratamiento.
- **Resumen de Productos**: Vea qué insumos específicos se aplicaron en fechas pasadas.

---

## 📁 Estructura del Proyecto

- `main.py`: Lógica de la interfaz de usuario y flujo de navegación (NiceGUI).
- `database.py`: Motor de persistencia y reglas de negocio SQL (SQLite).
- `static/uploads/consultas/`: Carpeta privada para fotos de pacientes (generada automáticamente).
- `requirements.md`: Documentación técnica detallada y requisitos del sistema.
- `dermofarmacia.db`: Base de datos local autoadministrada.

---

## 📸 Gestión de Medios
Las fotos se guardan automáticamente con una nomenclatura profesional:
`[YYYYMMDD]_[PatientName]_[Tipo]_[RandomID].jpg`
Esto asegura que, incluso fuera de la aplicación, las fotos sean fácilmente identificables.

---

## 👨‍💻 Desarrollo y Contribución
Este software utiliza un stack moderno y ligero:
- **NiceGUI**: Para una interfaz reactiva y de alto rendimiento.
- **SQLite3**: Para una persistencia de datos segura y portable.
- **TailwindCSS**: Estética visual premium y adaptable.

---
*DermoGestión - Profesionalización Digital para la Dermofarmacia.*