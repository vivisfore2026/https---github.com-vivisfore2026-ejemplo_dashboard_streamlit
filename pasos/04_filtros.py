# PASO 4 · Filtros: la página reacciona a lo que elige el usuario
#     streamlit run pasos/04_filtros.py
#
# IDEA CLAVE: cada vez que el usuario cambia un filtro, Streamlit ejecuta TODO el script otra vez,
# de arriba abajo. El filtro devuelve lo que eligió el usuario, y con eso se filtra el DataFrame.

import streamlit as st
import pandas as pd

st.set_page_config(page_title="Saber 11", page_icon="📊", layout="wide")


@st.cache_data
def cargar_datos():
    return pd.read_csv("datos/V2_saber11_cundinamarca_limpio.csv", index_col="estu_consecutivo")


df = cargar_datos()
st.title("Dashboard Saber 11 · Cundinamarca")

# --- Filtros en la barra lateral
st.sidebar.header("Filtros")

municipios = st.sidebar.multiselect(                      # varias opciones -> devuelve una LISTA
    "Municipio", options=sorted(df.municipio.unique()),
    placeholder="Todos los municipios")

naturaleza = st.sidebar.radio(                            # una opción -> devuelve un TEXTO
    "Naturaleza del colegio", ["Todas", "OFICIAL", "NO OFICIAL"])

zona = st.sidebar.selectbox("Zona", ["Todas", "URBANO", "RURAL"])   # lista desplegable, una opción

edad_min, edad_max = st.sidebar.slider(                   # rango -> devuelve dos números
    "Edad", min_value=14, max_value=30, value=(15, 20))

# --- Aplicar los filtros (empezamos con todos los datos y vamos quitando)
filtrado = df.copy()
if municipios:                                            # lista vacía = no filtrar
    filtrado = filtrado[filtrado.municipio.isin(municipios)]
if naturaleza != "Todas":
    filtrado = filtrado[filtrado.naturaleza == naturaleza]
if zona != "Todas":
    filtrado = filtrado[filtrado.zona == zona]
filtrado = filtrado[(filtrado.edad >= edad_min) & (filtrado.edad <= edad_max)]

# Si el filtro deja la tabla vacía, avisar y detener (para que no haya errores más abajo)
if filtrado.empty:
    st.warning("No hay estudiantes con esa combinación de filtros.")
    st.stop()

# --- Resultados: se recalculan solos con cada cambio
col1, col2, col3 = st.columns(3)
col1.metric("Estudiantes", f"{len(filtrado):,}".replace(",", "."))
col2.metric("Promedio global", round(filtrado.punt_global.mean(), 1),
            delta=round(filtrado.punt_global.mean() - df.punt_global.mean(), 1),   # diferencia vs. el departamento
            help="La flecha compara con el promedio de todo el departamento (262,8)")
col3.metric("Promedio matemáticas", round(filtrado.matematicas.mean(), 1))

st.subheader("Promedio por jornada (con los filtros aplicados)")
st.dataframe(filtrado.groupby("jornada")["punt_global"].agg(["count", "mean"]).round(1)
             .sort_values("mean", ascending=False))

# EJERCICIO: agregue un filtro de estrato (multiselect) y una métrica con el % de estudiantes
# con internet en el hogar: (filtrado.fami_tieneinternet == "Si").mean() * 100
