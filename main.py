from nicegui import ui, app
import database

# Inicializar la base de datos si no existe
database.init_db()

# Configuración de colores premium (estilo clínico/tecnológico)
ui.colors(
    primary="#d885b6",    # Sky blue
    secondary='#1e293b',  # Slate 800
    accent="#df7587",     # Rose
    positive="#7b7ccf",   # Emerald
    negative="#ef8a8a",   # Red
    info="#85a0cd",       # Blue
    warning="#a28450"     # Amber
)

def render_dashboard():
    with ui.column().classes('w-full max-w-6xl mx-auto p-6 mt-4'):
        # Título principal
        ui.label('Resumen de Inventario Activo').classes('text-3xl font-bold text-gray-800 dark:text-gray-100 mb-6')
        
        # Tarjetas de Estadísticas (KPIs)
        with ui.row().classes('w-full gap-6'):
            with ui.card().classes('flex-1 p-6 bg-white dark:bg-slate-800 shadow-xl rounded-2xl border-l-4 border-primary'):
                ui.label('Total Productos').classes('text-gray-500 dark:text-gray-400 text-sm uppercase tracking-wider font-semibold')
                ui.label('124').classes('text-5xl font-extrabold text-secondary dark:text-white mt-2')

            with ui.card().classes('flex-1 p-6 bg-white dark:bg-slate-800 shadow-xl rounded-2xl border-l-4 border-warning'):
                ui.label('Stock Próximo a Vencer').classes('text-gray-500 dark:text-gray-400 text-sm uppercase tracking-wider font-semibold')
                ui.label('12').classes('text-5xl font-extrabold text-warning mt-2')

            with ui.card().classes('flex-1 p-6 bg-white dark:bg-slate-800 shadow-xl rounded-2xl border-l-4 border-negative'):
                ui.label('Productos Caducados').classes('text-gray-500 dark:text-gray-400 text-sm uppercase tracking-wider font-semibold')
                ui.label('3').classes('text-5xl font-extrabold text-negative mt-2')

        ui.separator().classes('my-8 opacity-50')

        # Sección Central: Tabla y Acciones Rápidas
        with ui.row().classes('w-full gap-8'):
            
            # Tabla de Alertas de Trazabilidad
            with ui.column().classes('flex-[2_2_0%] w-full rounded-2xl bg-white dark:bg-slate-800 shadow-xl p-6'):
                with ui.row().classes('justify-between w-full items-center mb-6'):
                    ui.label('Alertas de Trazabilidad').classes('text-xl font-bold text-secondary dark:text-white')
                    ui.button('Ver Inventario Completo', icon='visibility', flat=True).classes('text-primary p-2')
                
                # Columnas para NiceGUI Table
                columns = [
                    {'name': 'producto', 'label': 'Producto', 'field': 'producto', 'required': True, 'align': 'left'},
                    {'name': 'activo', 'label': 'Principio Activo', 'field': 'activo', 'sortable': True, 'align': 'left'},
                    {'name': 'lote', 'label': 'Lote', 'field': 'lote', 'sortable': True, 'align': 'center'},
                    {'name': 'vencimiento', 'label': 'Vencimiento', 'field': 'vencimiento', 'sortable': True, 'align': 'center'},
                    {'name': 'estado', 'label': 'Estado', 'field': 'estado', 'align': 'center'},
                ]
                # Datos Mockup (En el futuro esto vendrá de `database.py`)
                rows = [
                    {'producto': 'Serum Vitamina C', 'activo': 'Ácido Ascórbico 15%', 'lote': 'L-2039', 'vencimiento': '2024-05-12', 'estado': '🔴 Crítico'},
                    {'producto': 'Crema Retinol', 'activo': 'Retinol 0.5%', 'lote': 'R-8488', 'vencimiento': '2024-11-20', 'estado': '🟢 Óptimo'},
                    {'producto': 'Peeling Químico', 'activo': 'Ácido Glicólico 30%', 'lote': 'P-1123', 'vencimiento': '2024-06-01', 'estado': '🟡 Alerta'},
                    {'producto': 'Protector Solar FPS50', 'activo': 'Óxido de Zinc', 'lote': 'S-0992', 'vencimiento': '2025-01-15', 'estado': '🟢 Óptimo'}
                ]
                
                ui.table(columns=columns, rows=rows, row_key='producto').classes('w-full text-left')

            # Acciones Rápidas
            with ui.column().classes('flex-[1_1_0%] bg-slate-50 dark:bg-slate-900 p-6 rounded-2xl shadow-inner border border-slate-200 dark:border-slate-700'):
                ui.label('Acciones Rápidas').classes('text-lg font-bold mb-6 text-secondary dark:text-white')
                
                with ui.button('Registrar Nuevo Producto', icon='add_box').classes('w-full mb-4 justify-start p-4 text-base rounded-xl shadow-md cursor-pointer transition-transform hover:scale-105'):
                    pass
                with ui.button('Nueva Consulta', icon='person_add', color='secondary').classes('w-full mb-4 justify-start p-4 text-base rounded-xl shadow-md cursor-pointer transition-transform hover:scale-105'):
                    pass
                with ui.button('Generar Reporte de Stock', icon='summarize', flat=True).classes('w-full justify-start p-4 text-base border border-primary text-primary rounded-xl hover:bg-primary/10 transition-colors'):
                    pass

@ui.page('/')
def index_page():
    # Barra de Navegación Superior (Header)
    with ui.header(elevated=True).classes('bg-secondary text-white justify-between items-center shadow-lg px-6 py-3'):
        with ui.row().classes('items-center'):
            ui.icon('science', size='2.5rem').classes('mr-3 text-primary drop-shadow-md')
            ui.label('DermoGestión').classes('text-2xl font-extrabold tracking-wide')
            ui.label('Biofarmacéutica').classes('text-2xl font-light tracking-wide opacity-80')
        
        with ui.row().classes('items-center gap-2'):
            ui.button('Inicio', icon='dashboard', flat=True).classes('text-primary font-bold')
            ui.button('Inventario', icon='inventory_2', flat=True).classes('text-white hover:text-primary transition-colors')
            ui.button('Pacientes', icon='people', flat=True).classes('text-white hover:text-primary transition-colors')
            ui.button('Consultas', icon='assignment', flat=True).classes('text-white hover:text-primary transition-colors')
            ui.separator().props('vertical').classes('mx-2 opacity-30')
            # Botón para activar/desactivar el modo oscuro
            ui.button(icon='dark_mode', on_click=app.dark_mode.toggle).props('flat round').classes('text-white hover:text-primary transition-colors')
            ui.avatar('P').classes('bg-primary text-white font-bold ml-4 cursor-pointer align-middle')
    
    # Contenido principal
    render_dashboard()

# Ejecutar la aplicación
ui.run(title='DermoGestión Biofarmacéutica', port=8080, dark=True)
