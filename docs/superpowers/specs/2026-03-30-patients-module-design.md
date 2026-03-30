# Spec: Módulo de Gestión de Pacientes e Historial Clínico

**Fecha**: 2026-03-30
**Alcance**: Implementación del directorio de pacientes, registro rápido y vinculación básica con consultas.

## 1. Objetivos
Digitalizar el registro de clientes del gabinete, permitiendo una búsqueda rápida por nombre o contacto y sentando las bases para el seguimiento de tratamientos personalizados.

## 2. Arquitectura de Datos (`database.py`)
Se añadirán las siguientes funciones:
- `add_paciente(nombre, telefono, correo, historial)`: Inserta un nuevo registro.
- `get_pacientes(filtro='')`: Retorna una lista de pacientes, opcionalmente filtrada por nombre o teléfono.
- `get_historial_paciente(paciente_id)`: Recupera todas las consultas asociadas a un ID.

## 3. Componentes de Interfaz (`main.py`)

### 3.1. Navegación y Páginas
- Implementar la ruta `@ui.page('/pacientes')`.
- Diseñar el layout de la página de pacientes:
  - Barra de búsqueda superior.
  - Tabla principal con columnas: `Nombre`, `Teléfono`, `Correo`, `Registro`, `Acciones`.
  - Botón flotante para "Añadir Paciente".

### 3.2. Diálogo de Registro Rápido (Dashboard)
- Reutilizar el estilo del diálogo de Inventario para el botón "Nueva Consulta" / "Registrar Paciente" en el dashboard principal.
- Campos: `Nombre Completo`, `Teléfono`, `Correo Electrónico`, `Notas/Alergias Iniciales`.

## 4. Flujo de Usuario
1. **Registro**: Usuario registra un paciente desde el Dashboard o la página de Pacientes.
2. **Búsqueda**: Usuario navega al directorio y filtra por nombre para encontrar una ficha.
3. **Consulta**: (Fase posterior) Al seleccionar un paciente, se podrá "Iniciar Consulta" para cargar productos del inventario usados en su sesión.

## 5. Diseño Visual
- Uso de `ui.avatar` en la tabla para mejorar la legibilidad visual.
- Notificaciones de éxito verdes al guardar.
- Estados vacíos (Empty states) amigables si no hay pacientes registrados.
