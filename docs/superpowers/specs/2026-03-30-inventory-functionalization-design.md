# Spec: Funcionalidad del Inventario (CRUD y Dashboard Reactivo)

**Fecha**: 2026-03-30
**Estado**: En Revisión (Aprobación de Diseño Inicial Pendiente)
**Alcance**: Implementación de la persistencia de datos para el módulo de Inventario y actualización dinámica del Dashboard.

## 1. Contexto y Objetivos
Transformar el dashboard estático actual de DermoGestión en una aplicación funcional que interactúa con SQLite3. El objetivo principal es permitir el registro de productos de dermofarmacia y que las estadísticas reflejen el estado real del stock.

## 2. Arquitectura de Datos (`database.py`)
Se implementarán las siguientes funciones para gestionar la capa de persistencia:

- `add_producto(marca, nombre, principio, cantidad, fecha_venc, lote)`: 
  - Inserta un nuevo registro en la tabla `productos`.
  - Valida que los campos obligatorios no sean nulos.
- `get_inventory_summary()`:
  - Retorna una lista de diccionarios con el estado calculado (🔴 Crítico, 🟡 Alerta, 🟢 Óptimo) basado en la `fecha_vencimiento`.
- `get_kpis()`:
  - `total_productos`: Conteo simple.
  - `proximos_vencer`: Productos con vencimiento < 30 días.
  - `caducados`: Productos con fecha < hoy.

## 3. Componentes de Interfaz (`main.py`)

### 3.1. Diálogo de Registro (`ui.dialog`)
Un modal flotante con los siguientes campos:
- `Nombre del Producto` (Texto, Requerido)
- `Marca` (Texto, Requerido)
- `Principio Activo` (Texto)
- `Cantidad` (Numérico)
- `Fecha de Vencimiento` (`ui.date`)
- `Lote` (Texto)

### 3.2. Dashboard Reactivo
- Las **Tarjetas de KPI** se encapsularán en una clase o función que permita su actualización parcial sin recargar la página.
- La **Tabla de Trazabilidad** se suscribirá al evento de "Guardado con Éxito" para refrescar sus filas.

## 4. Flujo de Usuario
1.  Usuario clica en "Registrar Nuevo Producto".
2.  Se abre el `ui.dialog` con el formulario.
3.  Usuario introduce datos y pulsa "Guardar".
4.  La lógica valida la entrada → Llama a `database.add_producto`.
5.  Se muestra un `ui.notify` de éxito.
6.  El diálogo se cierra.
7.  Los KPIs y la Tabla se actualizan mediante `.update()` o re-renderizado parcial.

## 5. Manejo de Errores
- **Validación Vacía**: Notificación roja si faltan campos obligatorios.
- **Error DB**: Captura de excepciones de SQLite con log y aviso al usuario.

## 6. Pruebas y Verificación
- Verificar inserción manual en `dermofarmacia.db`.
- Comprobar que el cálculo de estados (Rojo/Amarillo/Verde) funciona correctamente según la fecha actual.
- Validar persistencia tras reiniciar la aplicación.
