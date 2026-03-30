# Spec: Módulo de Consultas y Seguimiento Fotográfico (Antes/Después)

**Fecha**: 2026-03-30
**Estado**: En Revisión (Aprobación de Diseño Pendiente)
**Alcance**: Implementación del registro de sesiones clínicas, vinculación con productos del inventario (con descuento de stock) y sistema de comparación fotográfica.

## 1. Objetivos del Módulo
Permitir a los profesionales de dermofarmacia llevar un control preciso de cada sesión, documentando el progreso visual del paciente y asegurando que los insumos utilizados se descuenten automáticamente del inventario para mantener la trazabilidad.

## 2. Arquitectura de Datos (`database.py`)

### 2.1. Persistencia
- **Tabla `tratamientos` (Extensión)**:
  - `foto_antes` (TEXT): Ruta al archivo local.
  - `foto_despues` (TEXT): Ruta al archivo local.
- **Lógica Transaccional**:
  - `add_consulta(paciente_id, diagnostico, notas, productos_usados, fotos)`:
    - Inserta en `tratamientos`.
    - Itera e inserta en `tratamiento_productos`.
    - Itera y actualiza `productos` restando la cantidad.
  - `get_historial_completo(paciente_id)`: Retorna consultas con sus productos y fotos asociadas.

## 3. Manejo de Archivos (Multimedia)
- **Directorio Local**: `static/uploads/consultas/`.
- **Naming Pattern**: `[YYYYMMDD]_[PatientName]_[Tipo].jpg`.
  - Ejemplo: `20260330_JuanPerez_Antes.png`.

## 4. Interfaz de Usuario (`main.py`)

### 4.1. Punto de Acción (Directorio de Pacientes)
- Columna interactiva: Botón "Iniciar Consulta" (Icono: `analytics`).
- Al pulsar, se captura el contexto del paciente actual.

### 4.2. Diálogo de Consulta (Modal)
- **Sección 1: Datos Clínicos**: `Diagnóstico (Input)` y `Notas (Textarea)`.
- **Sección 2: Insumos (Inventory Link)**:
  - Selector dinámico de productos disponibles.
  - Input de cantidad.
  - Lista de "Productos a usar" con posibilidad de eliminar antes de guardar.
- **Sección 3: Registro Visual**:
  - Dos slots de `ui.upload`: "Foto Inicial" y "Foto Final".
  - Previsualización en miniatura.

## 5. Visualización de Resultados
- **Time-line de Consultas**: En la ficha del paciente, cada sesión mostrará un resumen de productos y un **comparador Side-by-Side** para el Antes/Después.

## 6. Verificación y Seguridad
- **Validación de Stock**: Impedir guardar si un producto usado supera el stock disponible.
- **Integridad de Archivos**: Limpieza automática si se falla al guardar en la DB (rollback manual de archivos).
