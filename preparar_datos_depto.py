# =====================================================================
#  Preparar los datos de SU departamento para el dashboard (proyecto final)
#  Descarga el Saber 11 2022-2 de su departamento desde datos.gov.co y lo limpia
#  igual que en la sesión 4, con las mismas columnas que usa app.py.
#
#  Ejecutar en la terminal, desde la carpeta app_saber11:
#      python preparar_datos_depto.py BOYACA
#  (nombre del departamento SIN tilde, como aparece en los datos)
# =====================================================================
import sys
import requests
import pandas as pd

URL_API = "https://www.datos.gov.co/resource/kgxf-xxbe.json"
PERIODO = "20224"
FECHA_EXAMEN = pd.Timestamp("2022-08-01")   # fecha aproximada de la prueba


def descargar(depto):
    """Trae de la API todas las filas del departamento y periodo."""
    params = {"cole_depto_ubicacion": depto, "periodo": PERIODO, "$limit": 400000}
    r = requests.get(URL_API, params=params, timeout=300)
    r.raise_for_status()
    datos = r.json()
    if not datos:
        sys.exit(f"La API no devolvió filas para '{depto}'. Revise el nombre (sin tilde, en MAYÚSCULAS).")
    return pd.DataFrame(datos)


def limpiar(df):
    """Misma limpieza de la sesión 4. Recibe los datos crudos (todas las columnas como texto)."""
    df = df.drop_duplicates()                                       # la API repite cada estudiante 2 veces
    df = df.drop_duplicates(subset="estu_consecutivo")

    df = df.rename(columns={"estu_genero": "genero", "estu_fechanacimiento": "fecha_nacimiento",
                            "cole_nombre_establecimiento": "colegio", "cole_mcpio_ubicacion": "municipio",
                            "cole_naturaleza": "naturaleza", "cole_area_ubicacion": "zona",
                            "cole_jornada": "jornada", "fami_estratovivienda": "estrato",
                            "punt_lectura_critica": "lectura", "punt_matematicas": "matematicas",
                            "punt_c_naturales": "ciencias", "punt_sociales_ciudadanas": "sociales",
                            "punt_ingles": "ingles"})

    puntajes = ["lectura", "matematicas", "ciencias", "sociales", "ingles", "punt_global"]
    df[puntajes] = df[puntajes].apply(pd.to_numeric, errors="coerce")       # la API entrega texto
    df["cole_cod_mcpio_ubicacion"] = pd.to_numeric(df["cole_cod_mcpio_ubicacion"], errors="coerce")

    # Faltantes
    df["estrato"] = df["estrato"].fillna("Sin Estrato")
    for c in ["fami_tieneinternet", "fami_tienecomputador", "cole_bilingue"]:
        df[c] = df[c].fillna("Sin dato")
    ingles_calc = 13 * df.punt_global / 5 - 3 * (df.lectura + df.matematicas + df.ciencias + df.sociales)
    df["ingles"] = df["ingles"].fillna(ingles_calc.round())
    df = df.dropna(subset=["punt_global"])

    # Tipos y columnas nuevas
    df["estrato_num"] = pd.to_numeric(df["estrato"].str.replace("Estrato ", ""), errors="coerce")
    df["fecha_nacimiento"] = pd.to_datetime(df["fecha_nacimiento"], format="%d/%m/%Y", errors="coerce")
    df["edad"] = (FECHA_EXAMEN - df["fecha_nacimiento"]).dt.days // 365
    df = df[df["edad"] >= 12]                                       # fechas imposibles

    # Textos
    df["colegio"] = df["colegio"].str.replace(r"\s+", " ", regex=True).str.strip()

    columnas = ["estu_consecutivo", "genero", "fecha_nacimiento", "cole_cod_dane_establecimiento", "colegio",
                "cole_cod_mcpio_ubicacion", "municipio", "naturaleza", "zona", "jornada", "cole_bilingue",
                "cole_caracter", "estrato", "fami_educacionmadre", "fami_educacionpadre", "fami_tieneinternet",
                "fami_tienecomputador", "fami_personashogar", "lectura", "matematicas", "ciencias", "sociales",
                "ingles", "desemp_ingles", "punt_global", "estrato_num", "edad"]
    for c in columnas:                    # si la API no trae alguna columna, se crea vacía
        if c not in df.columns:
            df[c] = None
    df["edad"] = df["edad"].astype(int)
    df["ingles"] = df["ingles"].astype(int)
    return df[columnas].set_index("estu_consecutivo")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit("Uso: python preparar_datos_depto.py NOMBRE_DEPARTAMENTO   (ej.: BOYACA)")
    depto = sys.argv[1].upper()
    print(f"Descargando {depto} {PERIODO} desde datos.gov.co (puede tardar 1-2 minutos)...")
    crudo = descargar(depto)
    print(f"  {len(crudo):,} filas descargadas")
    limpio = limpiar(crudo)
    salida = f"datos/V2_saber11_{depto.lower().replace(' ', '_')}_limpio.csv"
    limpio.to_csv(salida)
    print(f"  {len(limpio):,} estudiantes después de limpiar -> {salida}")
    print("\nAhora abra app.py y cambie estas dos líneas:")
    print(f'  DEPARTAMENTO = "{depto.title()}"')
    print(f'  ARCHIVO = "{salida}"')
