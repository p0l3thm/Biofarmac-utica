from nicegui import ui, app
import database
import os
import uuid
from datetime import datetime
from datetime import datetime

# Inicializar la base de datos si no existe
database.init_db()

# Servir archivos estáticos para las fotos
if not os.path.exists('static/uploads/consultas'):
    os.makedirs('static/uploads/consultas', exist_ok=True)
app.add_static_files('/static', 'static')

def setup_ui():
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

# Funciones de lógica de UI
def refresh_dashboard():
    kpis = database.get_kpis()
    label_total.set_text(str(kpis['total']))
    label_proximos.set_text(str(kpis['proximos']))
    label_caducados.set_text(str(kpis['caducados']))
    
    inventory_table.rows[:] = database.get_productos_con_estado()
    inventory_table.update()

async def save_product(dialog, data):
    try:
        database.add_producto(
            data['marca'], 
            data['nombre'], 
            data['principio'], 
            int(data['cantidad']), 
            data['unidad'], 
            data['fecha'], 
            data['lote']
        )
        ui.notify(f'Producto {data["nombre"]} registrado con éxito', type='positive', icon='check_circle')
        dialog.close()
        refresh_dashboard()
    except Exception as e:
        ui.notify(f'Error al registrar: {str(e)}', type='negative', icon='error')

async def save_patient(dialog, data):
    try:
        database.add_paciente(data['nombre'], data['telefono'], data['correo'], data['historial'])
        ui.notify(f'Paciente {data["nombre"]} registrado con éxito', type='positive', icon='person_add')
        dialog.close()
        if hasattr(ui.context.page, 'path') and ui.context.page.path == '/pacientes':
            refresh_patients()
    except Exception as e:
        ui.notify(f'Error: {str(e)}', type='negative')

def show_patient_dialog():
    with ui.dialog() as dialog, ui.card().classes('p-6 w-96 rounded-2xl'):
        ui.label('Registrar Nuevo Paciente').classes('text-xl font-bold mb-4 text-secondary')
        nombre = ui.input('Nombre Completo').classes('w-full mb-2').props('outlined dense')
        telefono = ui.input('Teléfono').classes('w-full mb-2').props('outlined dense')
        correo = ui.input('Correo Electrónico').classes('w-full mb-2').props('outlined dense')
        historial = ui.textarea('Historial Médico / Notas').classes('w-full mb-6').props('outlined dense')
        
        with ui.row().classes('w-full justify-end gap-2'):
            ui.button('Cancelar', on_click=dialog.close).props('flat')
            ui.button('Guardar', on_click=lambda: save_patient(dialog, {
                'nombre': nombre.value,
                'telefono': telefono.value,
                'correo': correo.value,
                'historial': historial.value
            })).props('elevated').classes('bg-primary text-white')
    dialog.open()

async def save_consultation(dialog, patient_id, data):
    try:
        # data['productos'] is a list of {'id': id, 'cantidad': amt}
        database.save_consultation(
            patient_id, 
            data['diagnostico'], 
            data['notas'], 
            data['productos_usados'],
            data.get('foto_antes'),
            data.get('foto_despues')
        )
        ui.notify('Consulta registrada con éxito y stock actualizado', type='positive', icon='medical_services')
        dialog.close()
        refresh_dashboard()
    except Exception as e:
        ui.notify(f'Error en consulta: {str(e)}', type='negative')

def show_consultation_dialog(patient_id, patient_name):
    # Variables de estado local para el diálogo
    productos_seleccionados = []
    fotos = {'antes': None, 'despues': None}
    
    with ui.dialog() as dialog, ui.card().classes('p-6 w-[500px] rounded-2xl'):
        ui.label(f'Nueva Consulta: {patient_name}').classes('text-xl font-bold mb-4 text-primary')
        
        with ui.tabs().classes('w-full') as tabs:
            tab_clinica = ui.tab('Clínica')
            tab_productos = ui.tab('Insumos')
            tab_fotos = ui.tab('Fotos')
            
        with ui.tab_panels(tabs, value=tab_clinica).classes('w-full'):
            with ui.tab_panel(tab_clinica):
                diag = ui.input('Diagnóstico').classes('w-full mb-2').props('outlined dense')
                notas = ui.textarea('Notas del Tratamiento').classes('w-full').props('outlined dense')
                
            with ui.tab_panel(tab_productos):
                ui.label('Productos Utilizados').classes('text-sm font-bold mb-2')
                inv = database.get_available_inventory()
                options = {p['id']: f"{p['nombre']} (Stock: {p['stock']} {p['unidad']})" for p in inv}
                
                with ui.row().classes('w-full items-center gap-2 mb-4'):
                    sel_prod = ui.select(options, label='Producto').classes('flex-1').props('outlined dense scrollable')
                    amt = ui.number('Cant.', value=1, min=0.1, step=0.1).classes('w-20').props('outlined dense')
                    
                    def add_to_list():
                        if sel_prod.value:
                            p_info = next(p for p in inv if p['id'] == sel_prod.value)
                            item = {'id': p_info['id'], 'nombre': p_info['nombre'], 'cantidad': amt.value, 'unidad': p_info['unidad']}
                            productos_seleccionados.append(item)
                            update_prod_list()
                            sel_prod.value = None
                    
                    ui.button(icon='add', on_click=add_to_list).props('round elevated').classes('bg-primary text-white')
                
                prod_list_container = ui.column().classes('w-full gap-1')
                def update_prod_list():
                    prod_list_container.clear()
                    for idx, p in enumerate(productos_seleccionados):
                        with prod_list_container, ui.row().classes('w-full justify-between items-center bg-slate-100 dark:bg-slate-700 p-2 rounded-lg'):
                            ui.label(f"{p['nombre']} - {p['cantidad']} {p['unidad']}").classes('text-xs')
                            ui.button(icon='delete', on_click=lambda i=idx: (productos_seleccionados.pop(i), update_prod_list())).props('flat dense').classes('text-negative')
                
            with ui.tab_panel(tab_fotos):
                def handle_upload(e, tipo):
                    ext = e.name.split('.')[-1]
                    fname = f"{datetime.now().strftime('%Y%m%d')}_{patient_name.replace(' ', '')}_{tipo}_{uuid.uuid4().hex[:6]}.{ext}"
                    fpath = os.path.join('static/uploads/consultas', fname)
                    with open(fpath, 'wb') as f:
                        f.write(e.content.read())
                    fotos[tipo] = f"/static/uploads/consultas/{fname}"
                    ui.notify(f"Foto {tipo} cargada")

                with ui.row().classes('w-full gap-4'):
                    with ui.column().classes('flex-1 items-center'):
                        ui.label('Antes').classes('text-xs font-bold')
                        ui.upload(on_upload=lambda e: handle_upload(e, 'antes'), auto_upload=True).classes('w-full scale-75').props('flat bordered')
                    with ui.column().classes('flex-1 items-center'):
                        ui.label('Después').classes('text-xs font-bold')
                        ui.upload(on_upload=lambda e: handle_upload(e, 'despues'), auto_upload=True).classes('w-full scale-75').props('flat bordered')

        with ui.row().classes('w-full justify-end mt-6 gap-2'):
            ui.button('Cancelar', on_click=dialog.close).props('flat')
            ui.button('Finalizar Consulta', on_click=lambda: save_consultation(dialog, patient_id, {
                'diagnostico': diag.value,
                'notas': notas.value,
                'productos_usados': productos_seleccionados,
                'foto_antes': fotos['antes'],
                'foto_despues': fotos['despues']
            })).props('elevated').classes('bg-primary text-white')
            
    dialog.open()

def show_timeline_dialog(patient_id, patient_name):
    with ui.dialog() as dialog, ui.card().classes('w-[900px] max-w-5xl h-[800px] rounded-3xl overflow-hidden p-0'):
        # Header del modal
        with ui.row().classes('w-full bg-secondary p-6 items-center justify-between text-white'):
            with ui.row().classes('items-center'):
                ui.icon('history', size='2rem').classes('mr-3 text-primary')
                ui.label(f'Evolución Clínica: {patient_name}').classes('text-2xl font-bold')
            ui.button(icon='close', on_click=dialog.close).props('flat text-color=white round')
            
        with ui.scroll_area().classes('w-full h-full p-8 bg-slate-50 dark:bg-slate-900'):
            history = database.get_historial_paciente(patient_id)
            
            if not history:
                with ui.column().classes('w-full items-center justify-center py-20 opacity-40'):
                    ui.icon('sentiment_dissatisfied', size='5rem')
                    ui.label('No hay consultas registradas aún para este paciente').classes('text-xl')
            else:
                with ui.column().classes('w-full gap-8'):
                    for session in history:
                        with ui.card().classes('w-full p-6 rounded-2xl shadow-md border-l-8 border-primary bg-white dark:bg-slate-800'):
                            # Fecha y Título
                            with ui.row().classes('w-full justify-between items-start mb-4'):
                                with ui.column():
                                    ui.label(session['fecha']).classes('text-xs text-gray-500 font-bold uppercase tracking-widest')
                                    ui.label(session['diagnostico']).classes('text-xl font-extrabold text-secondary dark:text-white')
                                
                                # Insumos como chips
                                with ui.row().classes('gap-2'):
                                    for p in session['productos']:
                                        ui.badge(f"{p['nombre']} ({p['cantidad']} {p['unidad']})", color='positive', outline=True).classes('px-3 py-1 rounded-full text-[10px]')
                            
                            ui.separator().classes('my-4 opacity-30')
                            
                            # Notas y Fotos
                            with ui.row().classes('w-full gap-6'):
                                # Panel de Notas
                                with ui.column().classes('flex-1'):
                                    ui.label('NOTAS DEL TRATAMIENTO').classes('text-[10px] font-bold text-primary mb-2 tracking-tighter')
                                    ui.label(session['notas']).classes('text-gray-700 dark:text-gray-300 italic text-sm leading-relaxed')

                                # Panel Comparativo (Fotos)
                                if session['foto_antes'] or session['foto_despues']:
                                    with ui.column().classes('flex-[2_2_0%]'):
                                        ui.label('SEGUIMIENTO VISUAL').classes('text-[10px] font-bold text-primary mb-2 tracking-tighter')
                                        with ui.row().classes('w-full gap-4'):
                                            if session['foto_antes']:
                                                with ui.column().classes('flex-1 items-center'):
                                                    ui.image(session['foto_antes']).classes('w-full h-40 rounded-xl shadow-lg object-cover cursor-pointer').on('click', lambda s=session['foto_antes']: ui.image(s).classes('fixed-center w-[80%] z-50 rounded-2xl'))
                                                    ui.label('Antes').classes('text-[9px] mt-1 opacity-50')
                                            if session['foto_despues']:
                                                with ui.column().classes('flex-1 items-center'):
                                                    ui.image(session['foto_despues']).classes('w-full h-40 rounded-xl shadow-lg object-cover cursor-pointer').on('click', lambda s=session['foto_despues']: ui.image(s).classes('fixed-center w-[80%] z-50 rounded-2xl'))
                                                    ui.label('Después').classes('text-[9px] mt-1 opacity-50')
                                else:
                                    with ui.column().classes('flex-1 items-center justify-center border-2 border-dashed border-gray-200 dark:border-gray-700 rounded-xl p-4'):
                                        ui.label('Sin registro fotográfico en esta sesión').classes('text-xs text-gray-400')
    dialog.open()

def refresh_patients(search=''):
    patients_table.rows[:] = database.get_pacientes(search)
    patients_table.update()

def show_registration_dialog():
    with ui.dialog() as dialog, ui.card().classes('p-6 w-96 rounded-2xl'):
        ui.label('Registrar Nuevo Producto').classes('text-xl font-bold mb-4 text-secondary')
        
        nombre = ui.input('Nombre del Producto').classes('w-full mb-2').props('outlined dense')
        marca = ui.input('Marca').classes('w-full mb-2').props('outlined dense')
        principio = ui.input('Principio Activo').classes('w-full mb-2').props('outlined dense')
        
        with ui.row().classes('w-full gap-2 mb-2'):
            cantidad = ui.number('Cantidad', value=0).classes('flex-1').props('outlined dense')
            unidad = ui.select(['ml', 'g', 'unidades'], value='ml').classes('flex-1').props('outlined dense')
        
        ui.label('Fecha de Vencimiento').classes('text-xs text-gray-500 mt-2')
        with ui.input('Fecha (AAAA-MM-DD)') as fecha:
            with fecha.add_slot('append'):
                ui.icon('edit_calendar').on('click', lambda: menu.open()).classes('cursor-pointer')
            with ui.menu() as menu:
                ui.date().bind_value(fecha)
        fecha.classes('w-full mb-2').props('outlined dense')
        
        lote = ui.input('Lote').classes('w-full mb-6').props('outlined dense')
        
        with ui.row().classes('w-full justify-end gap-2'):
            ui.button('Cancelar', on_click=dialog.close).props('flat')
            ui.button('Guardar', on_click=lambda: save_product(dialog, {
                'nombre': nombre.value,
                'marca': marca.value,
                'principio': principio.value,
                'cantidad': cantidad.value,
                'unidad': unidad.value,
                'fecha': fecha.value,
                'lote': lote.value
            })).props('elevated').classes('bg-primary text-white px-6')
        
    dialog.open()

def render_dashboard():
    global label_total, label_proximos, label_caducados, inventory_table
    with ui.column().classes('w-full max-w-6xl mx-auto p-6 mt-4'):
        # Título principal
        ui.label('Resumen de Inventario Activo').classes('text-3xl font-bold text-gray-800 dark:text-gray-100 mb-6')
        
        # Tarjetas de Estadísticas (KPIs)
        kpis = database.get_kpis()
        with ui.row().classes('w-full gap-6'):
            with ui.card().classes('flex-1 p-6 bg-white dark:bg-slate-800 shadow-xl rounded-2xl border-l-4 border-primary'):
                ui.label('Total Productos').classes('text-gray-500 dark:text-gray-400 text-sm uppercase tracking-wider font-semibold')
                label_total = ui.label(str(kpis['total'])).classes('text-5xl font-extrabold text-secondary dark:text-white mt-2')

            with ui.card().classes('flex-1 p-6 bg-white dark:bg-slate-800 shadow-xl rounded-2xl border-l-4 border-warning'):
                ui.label('Stock Próximo a Vencer').classes('text-gray-500 dark:text-gray-400 text-sm uppercase tracking-wider font-semibold')
                label_proximos = ui.label(str(kpis['proximos'])).classes('text-5xl font-extrabold text-warning mt-2')

            with ui.card().classes('flex-1 p-6 bg-white dark:bg-slate-800 shadow-xl rounded-2xl border-l-4 border-negative'):
                ui.label('Productos Caducados').classes('text-gray-500 dark:text-gray-400 text-sm uppercase tracking-wider font-semibold')
                label_caducados = ui.label(str(kpis['caducados'])).classes('text-5xl font-extrabold text-negative mt-2')

        ui.separator().classes('my-8 opacity-50')

        # Sección Central: Tabla y Acciones Rápidas
        with ui.row().classes('w-full gap-8'):
            
            # Tabla de Alertas de Trazabilidad
            with ui.column().classes('flex-[2_2_0%] w-full rounded-2xl bg-white dark:bg-slate-800 shadow-xl p-6'):
                with ui.row().classes('justify-between w-full items-center mb-6'):
                    ui.label('Alertas de Trazabilidad').classes('text-xl font-bold text-secondary dark:text-white')
                    ui.button('Ver Inventario Completo', icon='visibility').props('flat').classes('text-primary p-2')
                
                # Columnas para NiceGUI Table
                columns = [
                    {'name': 'producto', 'label': 'Producto', 'field': 'producto', 'required': True, 'align': 'left'},
                    {'name': 'activo', 'label': 'Principio Activo', 'field': 'activo', 'sortable': True, 'align': 'left'},
                    {'name': 'lote', 'label': 'Lote', 'field': 'lote', 'sortable': True, 'align': 'center'},
                    {'name': 'vencimiento', 'label': 'Vencimiento', 'field': 'vencimiento', 'sortable': True, 'align': 'center'},
                    {'name': 'estado', 'label': 'Estado', 'field': 'estado', 'align': 'center'},
                ]
                
                # Datos desde la base de datos
                rows = database.get_productos_con_estado()
                inventory_table = ui.table(columns=columns, rows=rows, row_key='producto').classes('w-full text-left')

            # Acciones Rápidas
            with ui.column().classes('flex-[1_1_0%] bg-slate-50 dark:bg-slate-900 p-6 rounded-2xl shadow-inner border border-slate-200 dark:border-slate-700'):
                ui.label('Acciones Rápidas').classes('text-lg font-bold mb-6 text-secondary dark:text-white')
                
                with ui.button('Registrar Nuevo Producto', icon='add_box', on_click=show_registration_dialog).classes('w-full mb-4 justify-start p-4 text-base rounded-xl shadow-md cursor-pointer transition-transform hover:scale-105'):
                    pass
                with ui.button('Nueva Consulta / Paciente', icon='person_add', color='secondary', on_click=show_patient_dialog).classes('w-full mb-4 justify-start p-4 text-base rounded-xl shadow-md cursor-pointer transition-transform hover:scale-105'):
                    pass
                with ui.button('Generar Reporte de Stock', icon='summarize').props('flat').classes('w-full justify-start p-4 text-base border border-primary text-primary rounded-xl hover:bg-primary/10 transition-colors'):
                    pass

@ui.page('/')
def index_page():
    setup_ui()
    # Barra de Navegación Superior (Header)
    with ui.header(elevated=True).classes('bg-secondary text-white justify-between items-center shadow-lg px-6 py-3'):
        with ui.row().classes('items-center'):
            ui.icon('science', size='2.5rem').classes('mr-3 text-primary drop-shadow-md')
            ui.label('DermoGestión').classes('text-2xl font-extrabold tracking-wide')
            ui.label('Biofarmacéutica').classes('text-2xl font-light tracking-wide opacity-80')
        
        with ui.row().classes('items-center gap-2'):
            ui.button('Inicio', icon='dashboard', on_click=lambda: ui.navigate.to('/')).props('flat').classes('text-white hover:text-primary transition-colors')
            ui.button('Inventario', icon='inventory_2').props('flat').classes('text-white hover:text-primary transition-colors')
            ui.button('Pacientes', icon='people', on_click=lambda: ui.navigate.to('/pacientes')).props('flat').classes('text-white hover:text-primary transition-colors')
            ui.button('Consultas', icon='assignment').props('flat').classes('text-white hover:text-primary transition-colors')
            ui.separator().props('vertical').classes('mx-2 opacity-30')
            # Botón para activar/desactivar el modo oscuro
            ui.button(icon='dark_mode', on_click=ui.dark_mode().toggle).props('flat round').classes('text-white hover:text-primary transition-colors')
            ui.avatar('P').classes('bg-primary text-white font-bold ml-4 cursor-pointer align-middle')
    
    # Contenido principal
    render_dashboard()

@ui.page('/pacientes')
def patients_page():
    global patients_table
    setup_ui()
    
    with ui.header(elevated=True).classes('bg-secondary text-white justify-between items-center shadow-lg px-6 py-3'):
        with ui.row().classes('items-center'):
            ui.icon('people', size='2.5rem').classes('mr-3 text-primary drop-shadow-md')
            ui.label('Directorio de Pacientes').classes('text-2xl font-extrabold tracking-wide')
        
        with ui.row().classes('items-center gap-2'):
            ui.button('Inicio', icon='dashboard', on_click=lambda: ui.navigate.to('/')).props('flat').classes('text-white hover:text-primary transition-colors')
            ui.button('Pacientes', icon='people').props('flat').classes('text-primary font-bold')
            ui.separator().props('vertical').classes('mx-2 opacity-30')
            ui.avatar('P').classes('bg-primary text-white font-bold ml-4 align-middle')

    with ui.column().classes('w-full max-w-6xl mx-auto p-6 mt-4'):
        with ui.row().classes('w-full justify-between items-center mb-6'):
            ui.label('Fichas de Clientes Clínicos').classes('text-3xl font-bold text-gray-800 dark:text-gray-100')
            ui.button('Registrar Paciente', icon='person_add', on_click=show_patient_dialog).classes('px-6 py-2 rounded-xl')

        # Buscador
        search = ui.input(placeholder='Buscar paciente por nombre...', on_change=lambda e: refresh_patients(e.value)).classes('w-full mb-6').props('outlined rounded dense icon=search')
        
        columns = [
            {'name': 'id', 'label': 'ID', 'field': 'id', 'align': 'left'},
            {'name': 'nombre', 'label': 'Nombre Completo', 'field': 'nombre', 'required': True, 'align': 'left'},
            {'name': 'telefono', 'label': 'Teléfono', 'field': 'telefono', 'align': 'left'},
            {'name': 'registro', 'label': 'Registro', 'field': 'registro', 'sortable': True},
            {'name': 'acciones', 'label': 'Acciones', 'field': 'acciones', 'align': 'center'},
        ]
        
        # Para que la tabla muestre el ID (necesario para la consulta)
        rows = database.get_pacientes()
        # Modificar get_pacientes en database.py para devolver el ID si es necesario, 
        # o asumimos que ya lo devuelve si actualizamos la query.
        
        patients_table = ui.table(columns=columns, rows=rows, row_key='nombre').classes('w-full bg-white dark:bg-slate-800 shadow-xl rounded-2xl')
        
        patients_table.add_slot('body-cell-acciones', '''
            <q-td :props="props">
                <q-btn flat round color="primary" icon="medical_services" @click="$parent.$emit('nueva_consulta', props.row)">
                    <q-tooltip>Nueva Consulta</q-tooltip>
                </q-btn>
                <q-btn flat round color="info" icon="history" @click="$parent.$emit('ver_historial', props.row)">
                    <q-tooltip>Ver Evolución</q-tooltip>
                </q-btn>
            </q-td>
        ''')
        
        # Eventos de la tabla
        patients_table.on('nueva_consulta', lambda e: show_consultation_dialog(e.args['id'], e.args['nombre']))
        patients_table.on('ver_historial', lambda e: show_timeline_dialog(e.args['id'], e.args['nombre']))

# Ejecutar la aplicación
ui.run(title='DermoGestión Biofarmacéutica', port=8080, dark=True)
