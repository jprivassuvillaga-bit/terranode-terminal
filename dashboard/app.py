import os
import sys
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go # <-- NUEVO: Para el velocímetro
from supabase import create_client, Client
from dotenv import load_dotenv

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
# <-- NUEVO: Importar tu motor quant
from analytics.friction_index import FrictionEngine 

# 1. Configuración de la Terminal
st.set_page_config(page_title="TerraNode Terminal", layout="wide", page_icon="🌍")
load_dotenv()

# 2. Conexión a la Base de Datos
@st.cache_resource
def init_connection() -> Client:
    url = os.getenv("SUPABASE_URL")
    key = os.getenv("SUPABASE_KEY")
    return create_client(url, key)

supabase = init_connection()

# 3. Encabezado de la Plataforma
st.title("🌍 TerraNode: BaseLoad Terminal (MVP)")
st.markdown("Monitor Cuantitativo de Riesgo Físico y Fricción Logística")
st.divider()

# --- NUEVO: EL ORÁCULO (ÍNDICE IFL) ---
st.subheader("🧠 Motor Cuantitativo: Índice de Fricción Logística (IFL)")

# Instanciar el motor y calcular en tiempo real
try:
    engine = FrictionEngine()
    ifl_score = engine.compute_ifl()
    
    # Crear el Velocímetro (Gauge Chart)
    fig_gauge = go.Figure(go.Indicator(
        mode = "gauge+number",
        value = ifl_score,
        domain = {'x': [0, 1], 'y': [0, 1]},
        title = {'text': "Nivel de Estrés Sistémico", 'font': {'size': 20}},
        gauge = {
            'axis': {'range': [0, 100], 'tickwidth': 1, 'tickcolor': "white"},
            'bar': {'color': "white"},
            'bgcolor': "rgba(0,0,0,0)",
            'borderwidth': 2,
            'bordercolor': "gray",
            'steps': [
                {'range': [0, 40], 'color': "#00cc96"},   # Verde: Holgura logística
                {'range': [40, 75], 'color': "#ffa15a"},  # Naranja: Alerta / Retrasos leves
                {'range': [75, 100], 'color': "#ef553b"}  # Rojo: Peligro inminente de escasez
            ],
            'threshold': {
                'line': {'color': "red", 'width': 4},
                'thickness': 0.75,
                'value': 85 # La línea donde Wall Street entra en pánico
            }
        }
    ))

    fig_gauge.update_layout(height=280, margin=dict(l=20, r=20, t=40, b=20), paper_bgcolor="rgba(0,0,0,0)", font={'color': "white"})

    # Centrar el gráfico en la pantalla
    col_g1, col_g2, col_g3 = st.columns([1, 2, 1])
    with col_g2:
        st.plotly_chart(fig_gauge, use_container_width=True)

except Exception as e:
    st.error(f"Error al calcular el IFL: {e}")

st.divider()

# 4. Estructura de Columnas Inferiores (Layout)
col1, col2 = st.columns(2)

# --- COLUMNA 1: El Ancla Financiera ---
with col1:
    st.subheader("📈 Ancla Financiera: Precio del Cobre")
    res_copper = supabase.table("commodity_prices").select("*").eq("commodity_id", "COPPER_GLOBAL").execute()
    
    if res_copper.data:
        df_copper = pd.DataFrame(res_copper.data)
        df_copper['observation_date'] = pd.to_datetime(df_copper['observation_date'])
        df_copper = df_copper.sort_values('observation_date')
        
        fig_copper = px.line(
            df_copper, x='observation_date', y='price_usd', 
            template="plotly_dark",
            labels={'observation_date': 'Fecha', 'price_usd': 'USD / Tonelada Mét.'}
        )
        st.plotly_chart(fig_copper, use_container_width=True)
    else:
        st.warning("Aún no hay datos financieros en la base de datos.")

# --- COLUMNA 2: El Cerebro Geoespacial ---
with col2:
    st.subheader("⚓ Nodos y Vectores: Infraestructura Física")
    res_ports = supabase.table("vw_physical_assets").select("*").execute()
    res_fleet = supabase.table("vw_fleet_telemetry").select("*").execute()
    
    if res_ports.data:
        df_ports = pd.DataFrame(res_ports.data)
        fig_map = px.scatter_mapbox(
            df_ports, lat="lat", lon="lon", 
            hover_name="name", hover_data=["country", "importance_weight"],
            color_discrete_sequence=["#ff4b4b"], zoom=3.5, height=450
        )
        
        if res_fleet.data:
            df_fleet = pd.DataFrame(res_fleet.data)
            hover_text = df_fleet['vessel_name'] + "<br>Velocidad: " + df_fleet['speed_knots'].astype(str) + " kts"
            
            fig_map.add_scattermapbox(
                lat=df_fleet['lat'], lon=df_fleet['lon'], mode='markers',
                marker=dict(size=9, color='#00d4ff', opacity=0.8),
                hovertext=hover_text, hoverinfo='text', name='Flota Minera'
            )

        fig_map.update_layout(
            mapbox_style="carto-darkmatter", margin={"r":0,"t":0,"l":0,"b":0}, showlegend=True
        )
        st.plotly_chart(fig_map, use_container_width=True)
    else:
        st.warning("Aún no hay nodos físicos registrados.")