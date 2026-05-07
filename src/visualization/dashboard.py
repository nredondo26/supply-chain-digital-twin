import streamlit as st
import pandas as pd
import pydeck as pdk
from src.simulation.engine import SupplyChainModel
from src.agents.entities import Supplier, Factory, Warehouse, Carrier
from src.utils.reporter import ResilienceReporter

st.set_page_config(page_title="Supply Chain Digital Twin", layout="wide", page_icon="🌎")

# Estilo Enterprise
st.markdown("""
    <style>
    .main { background-color: #0e1117; color: white; }
    .stMetric { background-color: #161b22; padding: 15px; border-radius: 10px; border: 1px solid #30363d; }
    </style>
    """, unsafe_allow_html=True)

st.title("🌎 Supply Chain Digital Twin: Enterprise Analytics")
st.sidebar.header("Control de Simulacin")

if 'model' not in st.session_state:
    try:
        st.session_state.model = SupplyChainModel()
        st.session_state.steps = 0
    except Exception as e:
        st.error(f"Error al inicializar el modelo: {e}")
        st.sidebar.error(f"Traceback: {e}")
        st.stop()

st.sidebar.divider()
st.sidebar.subheader("⚙️ Configuracin Global")
steps_to_run = st.sidebar.slider("Pasos por ejecucin", 1, 100, 20)
transport_mode = st.sidebar.selectbox("Modo de Transporte Preferido", ["Sea", "Air"])
chaos_enabled = st.sidebar.toggle("Activar Chaos Engine (IA)", value=False)
st.session_state.model.chaos_enabled = chaos_enabled

if st.sidebar.button("Ejecutar Simulacin"):
    # Actualizar modo de transporte en el modelo para nuevas solicitudes
    st.session_state.model.default_transport = transport_mode
    for _ in range(steps_to_run):
        st.session_state.model.step()
        st.session_state.steps += 1

# Pestaas
tab_monitor, tab_resilience, tab_finance, tab_designer = st.tabs([
    "🌎 Monitoreo Global", 
    "🧪 Laboratorio de Resiliencia", 
    "💰 P&L Financiero",
    "🏗️ Diseador de Red"
])

with tab_monitor:
    # KPIs
    col1, col2, col3 = st.columns(3)
    total_inv = st.session_state.model.get_total_inventory()
    active_ships = st.session_state.model.get_active_shipments()

    col1.metric("Inventario Total (Unidades)", f"{total_inv:,}")
    col2.metric("Envos Activos", active_ships)
    col3.metric("rdenes Completadas", st.session_state.model.fulfilled_orders)

    # Mapa de Flujos
    st.subheader("🌐 Monitoreo Global de Flujos")

    # Preparar datos para el mapa
    nodes_data = []
    for node in st.session_state.model.nodes.values():
        nodes_data.append({
            "name": node.name,
            "lon": node.pos[0],
            "lat": node.pos[1],
            "type": node.__class__.__name__,
            "status": node.status,
            "color": [255, 0, 0] if node.status == "Blocked" else ([0, 150, 255] if "Factory" in str(node.__class__) else [0, 255, 0])
        })

    nodes_df = pd.DataFrame(nodes_data)

    carrier_data = []
    for c in st.session_state.model.agents:
        if isinstance(c, Carrier):
            carrier_data.append({
                "lon": c.pos[0],
                "lat": c.pos[1],
                "qty": c.quantity
            })

    carrier_df = pd.DataFrame(carrier_data)

    # Preparar datos de rutas (ArcLayer) para carriers activos
    routes_data = []
    for c in st.session_state.model.agents:
        if isinstance(c, Carrier):
            routes_data.append({
                "from_lon": c.origin.pos[0],
                "from_lat": c.origin.pos[1],
                "to_lon": c.destination.pos[0],
                "to_lat": c.destination.pos[1],
            })
    routes_df = pd.DataFrame(routes_data)

    # Visualizacin con Pydeck
    view_state = pdk.ViewState(latitude=20, longitude=0, zoom=1.2, pitch=45)

    layers = [
        # Capa de Arcos (Rutas activas)
        pdk.Layer(
            "ArcLayer",
            routes_df,
            get_source_position=["from_lon", "from_lat"],
            get_target_position=["to_lon", "to_lat"],
            get_source_color=[0, 255, 255, 80],
            get_target_color=[255, 0, 255, 80],
            get_width=2,
        ),
        # Capa de Nodos
        pdk.Layer(
            "ScatterplotLayer",
            nodes_df,
            get_position=["lon", "lat"],
            get_color="color",
            get_radius=300000,
            pickable=True,
        ),
        # Capa de Envos (Iconos o puntos pequeos)
        pdk.Layer(
            "ScatterplotLayer",
            carrier_df,
            get_position=["lon", "lat"],
            get_color=[255, 255, 255],
            get_radius=150000,
            pickable=False,
        )
    ]

    st.pydeck_chart(pdk.Deck(
        layers=layers,
        initial_view_state=view_state,
        tooltip={"text": "{name} ({type}) - Status: {status}"}
    ))

with tab_resilience:
    st.subheader("🧪 Simulacin de Disrupciones (Stress Testing)")
    if st.session_state.model.chaos_enabled:
        st.warning("🔥 CHAOS ENGINE ACTIVO: La IA est generando eventos disruptivos aleatorios.")
    
    # Grid de nodos para bloquear
    cols_per_row = 3
    nodes_list = list(st.session_state.model.nodes.items())
    for i in range(0, len(nodes_list), cols_per_row):
        cols = st.columns(cols_per_row)
        for j, (node_id, node) in enumerate(nodes_list[i:i+cols_per_row]):
            status_color = "🔴" if node.status == "Blocked" else "🟢"
            if cols[j].button(f"{status_color} {node.name}", key=node_id):
                st.session_state.model.toggle_node_status(node_id)
                st.rerun()
            
    # Reporte de Impacto
    st.divider()
    col_a, col_b = st.columns(2)
    lost_prod = st.session_state.model.lost_production
    col_a.metric("Produccin Perdida (Unidades)", lost_prod, delta=f"-{lost_prod}" if lost_prod > 0 else 0, delta_color="inverse")
    col_b.metric("Envos Retrasados/Cancelados", st.session_state.model.delayed_shipments, delta_color="inverse")
    
    if st.session_state.model.lost_production > 0:
        st.error(f"⚠️ Alerta de Resiliencia: La cadena ha perdido {lost_prod} unidades debido a bloqueos en nodos crticos.")
        
    st.divider()
    if st.button("📄 Generar Reporte Comercial de Impacto"):
        report_text = ResilienceReporter.generate_summary(st.session_state.model)
        st.text_area("Reporte Generado", report_text, height=400)
        ResilienceReporter.save_report(report_text)
        st.success("Reporte guardado en data/resilience_report.txt")

with tab_finance:
    st.subheader("💰 Estado de Prdidas y Ganancias (P&L)")
    m = st.session_state.model
    
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Ingresos Totales", f"${m.total_revenue:,}")
    col2.metric("Costos Transporte", f"-${m.total_transport_costs:,}", delta_color="inverse")
    col3.metric("Costos Almacn", f"-${m.total_storage_costs:,}", delta_color="inverse")
    
    profit = m.total_revenue - (m.total_transport_costs + m.total_storage_costs)
    col4.metric("Utilidad Neta", f"${profit:,}", delta=f"{profit}")

    # Grfico de Costos
    st.divider()
    finance_data = pd.DataFrame({
        "Categora": ["Ingresos", "Costos Transporte", "Costos Almacn"],
        "Monto": [m.total_revenue, m.total_transport_costs, m.total_storage_costs]
    })
    st.bar_chart(finance_data, x="Categora", y="Monto")
    
    st.info("💡 Consejo: Usar el modo 'Air' aumenta la velocidad de entrega pero reduce drsticamente el margen de utilidad.")

with tab_designer:
    st.subheader("🏗️ Diseador de Red Personalizada")
    st.write("Agrega tus propios puntos de suministro, fbricas o centros logsticos.")
    
    with st.form("add_node_form"):
        col1, col2 = st.columns(2)
        name = col1.text_input("Nombre del Nodo", "Nueva Sede")
        node_type = col2.selectbox("Tipo de Nodo", ["Supplier", "Factory", "Warehouse"])
        
        col3, col4 = st.columns(2)
        lat = col3.number_input("Latitud", value=0.0, format="%.4f")
        lon = col4.number_input("Longitud", value=0.0, format="%.4f")
        
        param = st.number_input("Capacidad / Tasa de Produccin", value=100)
        
        if st.form_submit_button("➕ Agregar Nodo a la Red"):
            if node_type == "Supplier":
                new_node = Supplier(st.session_state.model, [lon, lat], name, param)
            elif node_type == "Factory":
                new_node = Factory(st.session_state.model, [lon, lat], name, param)
            else:
                new_node = Warehouse(st.session_state.model, [lon, lat], name, param)
            
            st.session_state.model.add_node(new_node)
            st.success(f"Nodo '{name}' agregado exitosamente.")
            st.rerun()

    st.divider()
    if st.button("🗑️ Reiniciar Red (Borrar todo)"):
        st.session_state.model.reset_network()
        st.success("Red reiniciada. Puedes empezar a diseñar desde cero.")
        st.rerun()

# Estadsticas de Inventario por Nodo
st.divider()
st.subheader("📦 Niveles de Inventario por Nodo")
inv_data = []
for node in st.session_state.model.nodes.values():
    current_inv = getattr(node, 'inventory', 0) + getattr(node, 'finished_goods', 0)
    inv_data.append({
        "Nodo": node.name,
        "Inventario": current_inv,
        "Punto de Reorden": getattr(node, 'reorder_point', 0)
    })
inv_df = pd.DataFrame(inv_data)
st.bar_chart(inv_df, x="Nodo", y=["Inventario", "Punto de Reorden"])

# Historial (Fuera de las pestaas para que sea siempre visible al fondo)
st.subheader("📊 Rendimiento Histrico de la Cadena")
history = st.session_state.model.datacollector.get_model_vars_dataframe()
if not history.empty:
    st.line_chart(history)
