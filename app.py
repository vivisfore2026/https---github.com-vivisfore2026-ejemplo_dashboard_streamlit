# =====================================================================
#  Dashboard Saber 11 · App final (sesión 11)
#  Ejecutar local:   streamlit run app.py
#  Para su departamento: cambie DEPARTAMENTO y ARCHIVO (vea preparar_datos_depto.py)
# =====================================================================
import streamlit as st
import pandas as pd
import plotly.express as px

# ---------------------------------------------------------------- configuración
DEPARTAMENTO = "Cundinamarca"
ARCHIVO = "datos/V2_saber11_cundinamarca_limpio.csv"
PERIODO = "2022-2"

st.set_page_config(page_title=f"Saber 11 · {DEPARTAMENTO}", page_icon="📊", layout="wide")

COLORES = {"OFICIAL": "#257de0", "NO OFICIAL": "#f47230"}
ORDEN = {"naturaleza": ["OFICIAL", "NO OFICIAL"]}   # mismo orden de la leyenda en todos los gráficos
ETIQUETAS = {"punt_global": "Puntaje global", "matematicas": "Matemáticas", "lectura": "Lectura crítica",
             "ingles": "Inglés", "naturaleza": "Naturaleza", "zona": "Zona", "jornada": "Jornada",
             "municipio": "Municipio", "estudiantes": "Estudiantes", "promedio": "Promedio global",
             "edad": "Edad", "evaluados": "Evaluados", "colegio": "Colegio"}


# ---------------------------------------------------------------- datos
@st.cache_data
def cargar_datos(ruta):
    return pd.read_csv(ruta, index_col="estu_consecutivo")


df = cargar_datos(ARCHIVO)
promedio_depto = df.punt_global.mean()

# ---------------------------------------------------------------- filtros (barra lateral)
st.sidebar.title(f"📊 Saber 11 · {DEPARTAMENTO}")
st.sidebar.caption(f"Periodo {PERIODO} · {len(df):,} estudiantes".replace(",", "."))
st.sidebar.header("Filtros")

f_mun = st.sidebar.multiselect("Municipio", sorted(df.municipio.unique()), placeholder="Todos")
f_nat = st.sidebar.multiselect("Naturaleza", ["OFICIAL", "NO OFICIAL"], placeholder="Todas")
f_zona = st.sidebar.multiselect("Zona", ["URBANO", "RURAL"], placeholder="Todas")
f_jor = st.sidebar.multiselect("Jornada", sorted(df.jornada.unique()), placeholder="Todas")

filtrado = df.copy()
if f_mun:
    filtrado = filtrado[filtrado.municipio.isin(f_mun)]
if f_nat:
    filtrado = filtrado[filtrado.naturaleza.isin(f_nat)]
if f_zona:
    filtrado = filtrado[filtrado.zona.isin(f_zona)]
if f_jor:
    filtrado = filtrado[filtrado.jornada.isin(f_jor)]

st.sidebar.divider()
st.sidebar.caption("Fuente: ICFES, *Resultados únicos Saber 11* (datos.gov.co), CC BY-SA 4.0.")

# ---------------------------------------------------------------- encabezado y KPIs
st.title(f"Resultados Saber 11 · {DEPARTAMENTO} {PERIODO}")
filtros_activos = [", ".join(x) for x in (f_mun, f_nat, f_zona, f_jor) if x]
st.caption("Filtros: " + (" · ".join(filtros_activos) if filtros_activos else "ninguno (todo el departamento)"))

if filtrado.empty:
    st.warning("No hay estudiantes con esa combinación de filtros. Quite alguno en la barra lateral.")
    st.stop()

k1, k2, k3, k4 = st.columns(4)
k1.metric("Estudiantes", f"{len(filtrado):,}".replace(",", "."))
k2.metric("Promedio global", f"{filtrado.punt_global.mean():.1f}",
          delta=(f"{filtrado.punt_global.mean() - promedio_depto:+.1f} vs. departamento"
                 if filtros_activos else None))                 # la flecha solo aparece si hay filtros
k3.metric("Colegios", filtrado.cole_cod_dane_establecimiento.nunique())
k4.metric("% en colegios no oficiales", f"{(filtrado.naturaleza == 'NO OFICIAL').mean() * 100:.1f} %")

# ---------------------------------------------------------------- pestañas
tab1, tab2, tab3, tab4 = st.tabs(["📈 Resumen", "⚖️ Comparaciones", "🏫 Colegios", "📋 Datos"])

with tab1:
    c1, c2 = st.columns(2)
    fig = px.histogram(filtrado, x="punt_global", color="naturaleza", barmode="overlay", histnorm="percent",
                       nbins=40, opacity=0.6, color_discrete_map=COLORES, category_orders=ORDEN, labels=ETIQUETAS,
                       title="Distribución del puntaje global")
    fig.update_layout(template="plotly_white", yaxis_title="% de estudiantes", legend_title_text="")
    c1.plotly_chart(fig, width="stretch")

    areas = (filtrado[["lectura", "matematicas", "ciencias", "sociales", "ingles"]].mean().round(1)
             .rename({"lectura": "Lectura", "matematicas": "Matemáticas", "ciencias": "Ciencias",
                      "sociales": "Sociales", "ingles": "Inglés"})
             .reset_index().set_axis(["prueba", "promedio"], axis=1))
    fig = px.bar(areas, x="prueba", y="promedio", text_auto=".1f", title="Promedio por prueba (0 a 100)",
                 color_discrete_sequence=["#2a9d8f"], labels={"prueba": "Prueba", "promedio": "Promedio"})
    fig.update_layout(template="plotly_white", yaxis_range=[0, 100])
    c2.plotly_chart(fig, width="stretch")

with tab2:
    c1, c2 = st.columns(2)
    orden = filtrado.groupby("jornada")["punt_global"].median().sort_values().index.tolist()
    fig = px.box(filtrado, x="jornada", y="punt_global", category_orders={"jornada": orden},
                 labels=ETIQUETAS, title="Puntaje global por jornada")
    fig.update_layout(template="plotly_white")
    c1.plotly_chart(fig, width="stretch")

    zn = filtrado.groupby(["zona", "naturaleza"])["punt_global"].agg(["count", "mean"]).round(1).reset_index()
    zn.columns = ["zona", "naturaleza", "estudiantes", "promedio"]
    fig = px.bar(zn, x="zona", y="promedio", color="naturaleza", barmode="group", text_auto=".1f",
                 hover_data=["estudiantes"], color_discrete_map=COLORES, category_orders=ORDEN,
                 labels=ETIQUETAS, title="Promedio por zona y naturaleza")
    fig.update_layout(template="plotly_white", yaxis_range=[0, 350], legend_title_text="")
    c2.plotly_chart(fig, width="stretch")

    edad = (filtrado[(filtrado.edad >= 15) & (filtrado.edad <= 22)]
            .groupby(["edad", "naturaleza"])["punt_global"].mean().round(1).reset_index())
    fig = px.line(edad, x="edad", y="punt_global", color="naturaleza", markers=True,
                  color_discrete_map=COLORES, category_orders=ORDEN, labels=ETIQUETAS,
                  title="Promedio global por edad")
    fig.update_layout(template="plotly_white", hovermode="x unified", legend_title_text="")
    st.plotly_chart(fig, width="stretch")

with tab3:
    min_eval = st.slider("Mínimo de evaluados por colegio", 5, 100, 20, step=5,
                         help="Los colegios con muy pocos estudiantes tienen promedios poco estables")
    col = (filtrado.groupby(["colegio", "municipio", "naturaleza"])
           .agg(evaluados=("punt_global", "count"), promedio=("punt_global", "mean"),
                lectura=("lectura", "mean"), matematicas=("matematicas", "mean"))
           .round(1).reset_index())
    col = col[col.evaluados >= min_eval]

    if col.empty:
        st.info("Ningún colegio cumple el mínimo de evaluados con estos filtros.")
    else:
        fig = px.scatter(col, x="lectura", y="matematicas", size="evaluados", color="naturaleza",
                         hover_name="colegio", hover_data=["municipio", "promedio"], size_max=28,
                         color_discrete_map=COLORES, category_orders=ORDEN, labels=ETIQUETAS,
                         title=f"Colegios: lectura vs. matemáticas ({len(col)} colegios)")
        fig.update_layout(template="plotly_white", legend_title_text="")
        st.plotly_chart(fig, width="stretch")

        top_n = st.number_input("¿Cuántos colegios mostrar en el ranking?", 5, 50, 10)
        ranking = col.sort_values("promedio", ascending=False).head(top_n).reset_index(drop=True)
        ranking.index = ranking.index + 1
        st.subheader(f"Top {top_n} colegios por promedio global")
        st.dataframe(ranking[["colegio", "municipio", "naturaleza", "evaluados", "promedio"]],
                     width="stretch",
                     column_config={"promedio": st.column_config.ProgressColumn(
                         "Promedio global", min_value=0, max_value=500, format="%.1f")})

with tab4:
    st.write(f"{len(filtrado):,} estudiantes con los filtros aplicados.".replace(",", "."))
    columnas = ["municipio", "colegio", "naturaleza", "zona", "jornada", "estrato", "genero", "edad",
                "lectura", "matematicas", "ciencias", "sociales", "ingles", "punt_global"]
    st.dataframe(filtrado[columnas], width="stretch", height=400)
    st.download_button("⬇️ Descargar CSV filtrado", filtrado[columnas].to_csv().encode("utf-8"),
                       file_name=f"saber11_{DEPARTAMENTO.lower()}_filtrado.csv", mime="text/csv")

    with st.expander("¿Cómo se limpiaron los datos?"):
        st.markdown("""
- Se eliminaron las filas duplicadas (cada estudiante aparecía 2 veces en la API).
- Se eliminaron estudiantes con fechas de nacimiento imposibles (menores de 12 años al presentar la prueba).
- Los faltantes de estrato se agruparon en *Sin Estrato*; los de internet y computador, en *Sin dato*.
- Los puntajes faltantes de inglés se calcularon con la fórmula del puntaje global del ICFES.
        """)
