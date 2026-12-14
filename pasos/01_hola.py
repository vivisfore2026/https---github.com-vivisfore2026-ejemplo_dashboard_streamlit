# PASO 1 · Mi primera app de Streamlit
# Ejecutar en la terminal de VS Code (desde la carpeta app_saber11):
#     streamlit run pasos/01_hola.py
# Se abre el navegador. Cada vez que guarde el archivo (Ctrl + S), pulse "Rerun" en la página.

import streamlit as st

st.title("Saber 11 · Cundinamarca 2022-2")          # título grande
st.header("Mi primer dashboard")                     # encabezado
st.subheader("Módulo de Análisis de Datos")          # subencabezado

st.write("Hola 👋 Esta página se escribió **solo con Python**.")   # st.write muestra casi cualquier cosa

st.markdown("""
Con **Markdown** se puede dar formato al texto:
- *cursiva*, **negrilla**
- listas
- [enlaces](https://www.datos.gov.co)
""")

st.info("Los datos son del ICFES: *Resultados únicos Saber 11*, datos.gov.co")   # cuadro azul
st.success("¡La app funciona!")                                                  # cuadro verde
st.warning("Esto es una advertencia")                                            # cuadro amarillo

st.divider()                                         # línea separadora
st.caption("Pie de página: texto pequeño y gris")

# EJERCICIO: agregue un st.header con su nombre y un st.markdown con 3 preguntas
# que quiera responder en su proyecto.
