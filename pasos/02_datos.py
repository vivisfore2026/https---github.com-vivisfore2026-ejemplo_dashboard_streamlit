# PASO 2 · Cargar datos, mostrar tablas y métricas
#     streamlit run pasos/02_datos.py

import streamlit as st
import pandas as pd

st.title("Saber 11 · Cundinamarca 2022-2")


# @st.cache_data guarda el resultado la primera vez.
# Sin esto, el CSV se leería de nuevo CADA vez que el usuario toca algo en la página.
@st.cache_data
def cargar_datos():
    return pd.read_csv("datos/V2_saber11_cundinamarca_limpio.csv", index_col="estu_consecutivo")


df = cargar_datos()

# Métricas (KPI): un número grande con su etiqueta
st.metric("Estudiantes evaluados", f"{len(df):,}".replace(",", "."))
st.metric("Promedio puntaje global", round(df.punt_global.mean(), 1))
st.metric("Municipios", df.municipio.nunique())

# Tabla interactiva: se puede ordenar con clic en el encabezado y buscar con la lupa
st.subheader("Primeras 100 filas")
st.dataframe(df.head(100))

# Una tabla resumen hecha con Pandas, igual que en las sesiones anteriores
st.subheader("Promedio por jornada")
resumen = df.groupby("jornada")["punt_global"].agg(["count", "mean"]).round(1).sort_values("mean", ascending=False)
st.dataframe(resumen)

# EJERCICIO: agregue una métrica con el promedio de matemáticas
# y una tabla con el número de estudiantes por zona (value_counts).
