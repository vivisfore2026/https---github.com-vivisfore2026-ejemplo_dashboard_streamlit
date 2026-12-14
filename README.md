# Dashboard Saber 11 · Cundinamarca 2022-2

App de Streamlit del módulo de Análisis de Datos con Python (sesiones 10 y 11).

## Estructura

```
app_saber11/
├── app.py                      ← dashboard final
├── preparar_datos_depto.py     ← descarga y limpia SU departamento desde datos.gov.co
├── requirements.txt            ← librerías que instala Streamlit Cloud
├── .streamlit/config.toml      ← colores del tema
├── datos/
│   └── V2_saber11_cundinamarca_limpio.csv
└── pasos/                      ← ejercicios guiados de la sesión 10 y 11
    ├── 01_hola.py
    ├── 02_datos.py
    ├── 03_layout.py
    ├── 04_filtros.py
    └── 05_graficos.py
```

## Ejecutar en su computador

```bash
pip install -r requirements.txt
streamlit run app.py
```

Se abre en el navegador en `http://localhost:8501`. Para detenerla: `Ctrl + C` en la terminal.

## Usar SU departamento (proyecto)

```bash
python preparar_datos_depto.py BOYACA
```

Luego cambie en `app.py` las líneas `DEPARTAMENTO` y `ARCHIVO` como indica el mensaje.

## Datos

ICFES, *Resultados únicos Saber 11* (kgxf-xxbe), Portal de Datos Abiertos de Colombia (datos.gov.co), licencia CC BY-SA 4.0.
Periodo 2022-2. Limpieza: duplicados eliminados, fechas imposibles eliminadas, faltantes tratados (sesión 4).
