import streamlit as st
import pandas as pd
from fpdf import FPDF
from datetime import datetime
import os
from supabase import create_client, Client

# --- ☁️ CONEXIÓN ---
URL_NUBE = "https://njzftuxpecstjxlurqjc.supabase.co"
KEY_NUBE = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6Im5qemZ0dXhwZWNzdGp4bHVycWpjIiwicm9sZSI6ImFub24iLCJpYXQiOjE3NzMyNzkzMjYsImV4cCI6MjA4ODg1NTMyNn0.WdW1Ozfz-amcR7enTp5UYG8_2cBzAfxfvnLk58XzBAk"
supabase: Client = create_client(URL_NUBE, KEY_NUBE)

st.set_page_config(page_title="Grupo Visión Pro", layout="wide")
st.markdown("""<style>
    /* Color de fondo del menú lateral */
    [data-testid="stSidebar"] { 
        background-color: #003366 !important; 
        min-width: 25vw !important; 
    }
    
    /* ESTILO DE LOS BOTONES DEL MENÚ */
    .stButton>button {
        width: 100% !important;
        height: 100px !important; /* Más altos */
        font-size: 60px !important; /* ¡LETRA MÁS GRANDE! */
        font-weight: bold !important; /* Negrita */
        border-radius: 15px !important; /* Bordes redondeados */
        margin-bottom: 10px !important;
        text-align: left !important;
        padding-left: 20px !important;
    }

    /* Color cuando el botón está ACTIVO (Seleccionado) */
    .stButton>button[kind="primary"] {
        background-color: #FF8C00 !important; /* Naranja fuerte */
        color: white !important;
        border: 2px solid white !important;
    }

    /* Color cuando el botón está INACTIVO */
    .stButton>button[kind="secondary"] {
        background-color: #004a99 !important;
        color: #e0e0e0 !important;
        border: 1px solid #0056b3 !important;
    }
</style>""", unsafe_allow_html=True)
# --- 🚀 FUNCIONES DE DATOS ---
def get_productos():
    res = supabase.table("excursiones").select("*").execute()
    return pd.DataFrame(res.data)

def guardar_reserva(datos):
    supabase.table("reservas").insert(datos).execute()

# --- 🖥️ LÓGICA DE MENÚ ---
if 'menu' not in st.session_state: st.session_state.menu = "INICIO"

with st.sidebar:
    st.image("LogoGV.jpg", use_container_width=True)
    opciones = ["INICIO", "COMPRAR SERVICIO", "SOPORTE", "⚙️ ADMINISTRACIÓN"]
    for opt in opciones:
        es_activo = st.session_state.menu == opt
        if st.button(f"{opt} ➜" if es_activo else opt, type="primary" if es_activo else "secondary", use_container_width=True):
            st.session_state.menu = opt
            st.rerun()

# --- SECCIONES ---

if st.session_state.menu == "INICIO":
    st.title("¡Bienvenidos a Bariloche!")
    st.info("🌦️ Clima: 12°C | 🛣️ Rutas: Habilitadas")
    st.markdown("### 🏔️ Servicios Disponibles 24hs")
    st.write("Selecciona 'Comprar Servicio' para ver las ofertas actuales.")

elif st.session_state.menu == "⚙️ ADMINISTRACIÓN":
    st.title("🛠️ Panel de Control Grupo Visión")
    
    with st.expander("➕ Cargar Nuevo Producto (Estilo Civitatis)"):
        with st.form("nuevo_p"):
            n = st.text_input("Nombre de la Actividad")
            d = st.text_area("Descripción")
            c1, c2, c3 = st.columns(3)
            rub = c1.selectbox("Categoría", ["Excursión", "Traslado", "Nieve", "Alquiler Auto", "Gastronomía"])
            dur = c2.text_input("Duración (ej: 4h, Todo el día)")
            h_ini = c3.text_input("Hora de Inicio (ej: 09:00)")
            st.write("---")
            st.subheader("💰 Precios")
            p1, p2, p3 = st.columns(3)
            p_a = p1.number_input("Precio Adulto", min_value=0.0)
            p_m = p2.number_input("Precio Menor", min_value=0.0)
            p_j = p3.number_input("Precio Jubilado", min_value=0.0)
            st.write("---")
            st.subheader("🌟 Características")
            col_a, col_b, col_c = st.columns(3)
            c_gratis = col_a.checkbox("Cancelación Gratuita")
            r_hotel = col_b.checkbox("Recogida en el Hotel")
            accesible = col_c.checkbox("Accesible Silla de Ruedas")
            
            if st.form_submit_button("Guardar en Supabase"):
                datos = {"nombre": n, "descripcion": d, "rubro": rub, "duracion": dur, "hora_inicio": h_ini,
                         "cancelacion_gratuita": c_gratis, "recogida_hotel": r_hotel, "accesible_silla": accesible,
                         "precio_adulto": p_a, "precio_menor": p_m, "precio_jubilado": p_j}
                try:
                    supabase.table("excursiones").insert(datos).execute()
                    st.success("¡Actividad publicada con éxito!")
                    st.rerun()
                except Exception as e:
                    st.error(f"Error al guardar en Supabase: {e}")

    st.write("### Listado de Productos Actuales")
    df_actual = get_productos()
    st.dataframe(df_actual, use_container_width=True)

    if not df_actual.empty:
        col_del, col_edit = st.columns(2)
        with col_del:
            with st.expander("❌ Eliminar un Producto"):
                opciones_borrar = [f"{row['id']} - {row['nombre']}" for _, row in df_actual.iterrows()]
                seleccion = st.selectbox("Selecciona para eliminar", opciones_borrar)
                id_a_borrar = int(seleccion.split(" - ")[0])
                if st.button("CONFIRMAR ELIMINACIÓN"):
                    supabase.table("excursiones").delete().eq("id", id_a_borrar).execute()
                    st.rerun()
        with col_edit:
            with st.expander("📝 Modificar Precios"):
                prod_edit = st.selectbox("Selecciona para editar", df_actual['nombre'].tolist())
                datos_edit = df_actual[df_actual['nombre'] == prod_edit].iloc[0]
                with st.form("form_edit"):
                    n_p_a = st.number_input("Precio Adulto", value=float(datos_edit['precio_adulto']))
                    if st.form_submit_button("ACTUALIZAR"):
                        supabase.table("excursiones").update({"precio_adulto": n_p_a}).eq("id", datos_edit['id']).execute()
                        st.rerun()

elif st.session_state.menu == "COMPRAR SERVICIO":
    st.title("🎟️ Reserva Estilo Civitatis")
    df_p = get_productos()
    if df_p.empty:
        st.warning("No hay productos cargados.")
    else:
        eleccion = st.selectbox("¿Qué quieres reservar?", df_p['nombre'].tolist())
        p_data = df_p[df_p['nombre'] == eleccion].iloc[0]
        st.write(f"**Descripción:** {p_data['descripcion']}")
        with st.form("reserva_final"):
            c1, c2 = st.columns(2)
            nom = c1.text_input("Nombre y Apellido")
            email = c2.text_input("Email")
            fec = c2.date_input("Fecha")
            ca, cm, cj = st.columns(3)
            cant_a = ca.number_input("Adultos", 0, 50, 1)
            cant_m = cm.number_input("Menores", 0, 50, 0)
            cant_j = cj.number_input("Jubilados", 0, 50, 0)
            total = (cant_a * p_data['precio_adulto']) + (cant_m * p_data['precio_menor']) + (cant_j * p_data['precio_jubilado'])
            st.markdown(f"## 💰 TOTAL: ${total:,.2f}")
            if st.form_submit_button("CONFIRMAR RESERVA"):
                datos_res = {"cliente": nom, "servicio": eleccion, "fecha_viaje": str(fec), "total": total}
                guardar_reserva(datos_res)
                st.success("¡Reserva confirmada!")