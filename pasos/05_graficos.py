# PASO 5 · Gráficos interactivos de Plotly que cambian con los filtros
#     streamlit run pasos/05_graficos.py

import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="Saber 11", page_icon="📊", layout="wide")

COLORES = {"OFICIAL": "#257de0", "NO OFICIAL": "#f47230"}          # los mismos de la sesión 9
ETIQUETAS = {"punt_global": "Puntaje global", "jornada": "Jornada", "naturaleza": "Naturaleza",
             "zona": "Zona", "promedio": "Promedio global", "estudiantes": "Estudiantes"}


@st.cache_data
def cargar_datos():
    return pd.read_csv("datos/V2_saber11_cundinamarca_limpio.csv", index_col="estu_consecutivo")


df = cargar_datos()
st.title("Dashboard Saber 11 · Cundinamarca")

# Filtro
municipios = st.sidebar.multiselect("Municipio", sorted(df.municipio.unique()), placeholder="Todos")
filtrado = df[df.municipio.isin(municipios)] if municipios else df

# Gráfico 1: barras por jornada (preparar con Pandas, graficar con Plotly, mostrar con Streamlit)
por_jornada = (filtrado.groupby("jornada")["punt_global"].agg(["count", "mean"]).round(1)
               .reset_index().rename(columns={"count": "estudiantes", "mean": "promedio"})
               .sort_values("promedio"))
fig1 = px.bar(por_jornada, x="jornada", y="promedio", text_auto=".1f", hover_data=["estudiantes"],
              labels=ETIQUETAS, title="Promedio global por jornada")
fig1.update_layout(template="plotly_white", yaxis_range=[0, 350])

# Gráfico 2: histograma por naturaleza
fig2 = px.histogram(filtrado, x="punt_global", color="naturaleza", barmode="overlay",
                    histnorm="percent", nbins=40, opacity=0.6, color_discrete_map=COLORES,
                    labels=ETIQUETAS, title="Distribución del puntaje global")
fig2.update_layout(template="plotly_white", yaxis_title="% de estudiantes")

# Dos gráficos lado a lado
col1, col2 = st.columns(2)
col1.plotly_chart(fig1, width="stretch")     # width="stretch": ocupa todo el ancho de la columna
col2.plotly_chart(fig2, width="stretch")

# EJERCICIO: agregue debajo un px.box del puntaje global por zona, con color por naturaleza.
