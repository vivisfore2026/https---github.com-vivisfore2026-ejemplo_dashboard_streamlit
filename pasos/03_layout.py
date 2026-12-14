# PASO 3 · Organizar la página: barra lateral, columnas, pestañas y expansores
#     streamlit run pasos/03_layout.py

import streamlit as st
import pandas as pd

st.set_page_config(page_title="Saber 11", page_icon="📊", layout="wide")   # SIEMPRE va primero


@st.cache_data
def cargar_datos():
    return pd.read_csv("datos/V2_saber11_cundinamarca_limpio.csv", index_col="estu_consecutivo")


df = cargar_datos()

# --- Barra lateral: todo lo que empiece con st.sidebar va a la izquierda
st.sidebar.title("Saber 11")
st.sidebar.write("Cundinamarca · periodo 2022-2")
st.sidebar.caption("Fuente: ICFES, datos.gov.co")

st.title("Dashboard Saber 11 · Cundinamarca")

# --- Columnas: dividen el ancho de la página
col1, col2, col3, col4 = st.columns(4)
col1.metric("Estudiantes", f"{len(df):,}".replace(",", "."))
col2.metric("Promedio global", round(df.punt_global.mean(), 1))
col3.metric("Municipios", df.municipio.nunique())
col4.metric("Colegios", df.cole_cod_dane_establecimiento.nunique())

# --- Pestañas: contenido separado que el usuario elige
tab1, tab2 = st.tabs(["📋 Por jornada", "🏫 Por naturaleza"])

with tab1:                                  # todo lo que está dentro del "with" va en esa pestaña
    st.subheader("Promedio por jornada")
    st.dataframe(df.groupby("jornada")["punt_global"].mean().round(1).sort_values(ascending=False))

with tab2:
    st.subheader("Promedio por naturaleza del colegio")
    st.dataframe(df.groupby("naturaleza")["punt_global"].mean().round(1))

# --- Expansor: contenido que se abre con un clic (ideal para explicaciones o datos crudos)
with st.expander("Ver las primeras filas de los datos"):
    st.dataframe(df.head(50))

# EJERCICIO: agregue una tercera pestaña "Por zona" con el promedio por zona,
# y ponga dentro de ella dos columnas: a la izquierda la tabla y a la derecha un st.metric
# con la diferencia entre URBANO y RURAL.
