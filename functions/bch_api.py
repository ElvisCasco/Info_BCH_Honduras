import urllib.request, json
import plotly.express as px
import polars as pl
import os

from IPython.display import Markdown
from tabulate import tabulate

# clave_asignada = "REEMPLAZAR_CON_SU_CLAVE_BCH" #Favor ingresar la clave proporcionada.
# La variable clave_asignada se define en el documento que ejecuta este archivo
# y queda disponible como variable global para todas las funciones.

# Las funciones que ejecutan los procesos están guardadas
# en el archivo "/functions/bch_api.py";
# si se ejecuta este código en otra ruta, debe sustituirse el path:
# file_path + "/functions/bch_api.py"

# Nombres de las columnas de niveles generadas a partir de "Descripcion" y "Grupo"
_NIV_DESCR = [f"Niv_Descr_{i}" for i in range(1, 9)]
_NIV_GR = [f"Niv_Gr_{i}" for i in range(1, 6)]

#####---------------------------------------------------------------------------------------#####
# A partir de código elaborado por Gabriela López:
# https://colab.research.google.com/drive/1R3zpo3L27ypjD7v_FO7GeFPQ_2GeEFKd?usp=sharing
def get_info(url, hdr):
    req = urllib.request.Request(url, headers=hdr)
    req.get_method = lambda: 'GET'
    response = urllib.request.urlopen(req)
    data = json.loads(response.read().decode('utf-8'))
    df = pl.DataFrame(data)
    return df

def _serie_a_polars(data, descripcion):
    # Convierte la respuesta de cifras de la API en un DataFrame de polars
    # con columna "Fecha" (Date) y los valores nombrados con la descripción.
    return (
        data.select(
            pl.col("Fecha").str.to_datetime(strict=False).cast(pl.Date),
            pl.col("Valor").alias(descripcion),
        )
        .sort("Fecha")
        .unique(maintain_order=True)
    )

def get_df(id):
    hdr = {'Cache-Control': 'no-cache', 'clave': clave_asignada}
    url_0 = "https://bchapi-am.azure-api.net/api/v1/indicadores?formato=Json"
    url = f'https://bchapi-am.azure-api.net/api/v1/indicadores/{id}/cifras'
    all_variables = get_info(url_0, hdr)
    data = get_info(url, hdr)
    descripcion = all_variables["Descripcion"][id - 1]
    return _serie_a_polars(data, descripcion)

def get_df_interno(id):
    hdr = {'Cache-Control': 'no-cache', 'clave': clave_asignada}
    url_0 = "https://servicios.bch.hn/swagger/api/v1/indicadores?formato=Json"
    url = f'https://servicios.bch.hn/swagger/api/v1/indicadores/{id}/cifras'
    all_variables = get_info(url_0, hdr)
    data = get_info(url, hdr)
    descripcion = all_variables["Descripcion"][id - 1]
    return _serie_a_polars(data, descripcion)

def _plot_serie(data, titulo):
    df = data.select(
        pl.col("Fecha").str.to_datetime(strict=False).cast(pl.Date),
        pl.col("Valor"),
    ).sort("Fecha")
    fig = px.line(df, x="Fecha", y="Valor", title=titulo)
    fig.update_layout(
        autosize=False,
        width=800,
        height=500,
        template='plotly_white',
        showlegend=False)
    fig.update_xaxes(title=None)
    fig.update_yaxes(title=None)
    fig.show()

def get_plot(id):
    hdr = {'Cache-Control': 'no-cache', 'clave': clave_asignada}
    url_0 = "https://bchapi-am.azure-api.net/api/v1/indicadores?formato=Json"
    url = f'https://bchapi-am.azure-api.net/api/v1/indicadores/{id}/cifras'
    all_variables = get_info(url_0, hdr)
    data = get_info(url, hdr)
    _plot_serie(data, all_variables["Descripcion"][id - 1])

def get_plot_interno(id):
    hdr = {'Cache-Control': 'no-cache', 'clave': clave_asignada}
    url_0 = "https://servicios.bch.hn/swagger/api/v1/indicadores?formato=Json"
    url = f'https://servicios.bch.hn/swagger/api/v1/indicadores/{id}/cifras'
    all_variables = get_info(url_0, hdr)
    data = get_info(url, hdr)
    _plot_serie(data, all_variables["Descripcion"][id - 1])

#####---------------------------------------------------------------------------------------#####
# Helper: agrega columnas de niveles de Descripcion y Grupo.
# Niv_Descr = número de niveles (partes separadas por "-") de la Descripcion.
# Niv_Gr    = número de niveles (partes separadas por "-") del Grupo.
def _agregar_niveles(dfmeta):
    df = dfmeta if isinstance(dfmeta, pl.DataFrame) else pl.DataFrame(dfmeta)
    return df.with_columns(
        pl.col("Descripcion").str.split_exact("-", 7)
            .struct.rename_fields(_NIV_DESCR).alias("_descr"),
        (pl.col("Descripcion").str.count_matches("-", literal=True) + 1)
            .alias("Niv_Descr"),
        pl.col("Grupo").str.split_exact("-", 4)
            .struct.rename_fields(_NIV_GR).alias("_gr"),
        (pl.col("Grupo").str.count_matches("-", literal=True) + 1)
            .alias("Niv_Gr"),
    ).unnest("_descr", "_gr")

#####---------------------------------------------------------------------------------------#####
# Proceso para obtener información de los grupos
def get_groups():
    url = "https://bchapi-am.azure-api.net/api/v1/indicadores?formato=Json"
    hdr = {'Cache-Control': 'no-cache', 'clave': clave_asignada}
    dfmeta = get_info(url, hdr)
    return dfmeta

def get_groups_interno():
    url = "https://servicios.bch.hn/swagger/api/v1/indicadores?formato=Json"
    hdr = {'Cache-Control': 'no-cache', 'clave': clave_asignada}
    dfmeta = get_info(url, hdr)
    return dfmeta

def get_groups_vscode():
    url = "https://bchapi-am.azure-api.net/api/v1/indicadores?formato=Json"
    hdr = {'Cache-Control': 'no-cache', 'clave': clave_asignada}
    dfmeta = get_info(url, hdr)
    return dfmeta

#####---------------------------------------------------------------------------------------#####
# Proceso para obtener información de las variables
# y guardarlas en archivo (con niveles de Descripción y Grupo).
def save_variables():
    file_path = os.path.dirname(__file__)
    df_all = _agregar_niveles(get_groups())
    df_all.write_csv(file_path + "/api/variables.csv", separator=";")
    return df_all

def save_variables_vscode():
    file_path = os.getcwd()
    df_all = _agregar_niveles(get_groups_vscode())
    df_all.write_csv(file_path + "/api/variables.csv", separator=";")
    return df_all

def _resumen_grupos(df_all, file_path):
    # Resumen por Grupo, con niveles y número de variables por grupo.
    res_grupo = (
        df_all.group_by("Grupo")
        .agg(pl.col("Id").len().alias("N_Variables"))
        .sort("N_Variables", descending=True)
    )
    print(str(res_grupo["N_Variables"].sum()) + " variables")
    print(str(len(res_grupo)) + " grupos")
    res_grupo = res_grupo.with_columns(
        pl.col("Grupo").str.split_exact("-", 4)
            .struct.rename_fields(_NIV_GR).alias("_gr"),
        (pl.col("Grupo").str.count_matches("-", literal=True) + 1).alias("Niv_Gr"),
    ).unnest("_gr").sort(["Niv_Gr", "N_Variables"], descending=[True, True])
    res_grupo.write_csv(file_path + "/api/grupos.csv", separator=";")
    return res_grupo

def save_groups():
    file_path = os.path.dirname(__file__)
    df_all = _agregar_niveles(get_groups())
    df_all.write_csv(file_path + "/api/variables.csv", separator=";")
    return _resumen_grupos(df_all, file_path)

def save_groups_vscode():
    file_path = os.getcwd()
    df_all = _agregar_niveles(get_groups_vscode())
    df_all.write_csv(file_path + "/api/variables.csv", separator=";")
    return _resumen_grupos(df_all, file_path)

#####---------------------------------------------------------------------------------------#####
# Funciones para obtener niveles de la API por grupos
def res_nivel_1():
    df = save_groups_vscode()
    variable_0 = "Niv_Gr_1"
    variable_1 = "Niv_Gr_2"
    df = df.group_by(variable_0
        ).agg(
            pl.col(variable_0).len().alias("N_Variables"),
            pl.col(variable_1).n_unique().alias("N_Subgrupos")
        ).sort(["N_Variables", "N_Subgrupos"], descending=[True, True])
    print(str(df["N_Variables"].sum()) + " variables")
    print(str(df["Niv_Gr_1"].len()) + " grupos")
    print(str(df["N_Subgrupos"].sum()) + " subgrupos")
    return df

def res_nivel_2(nivel_1):
    df = save_groups_vscode()
    variable_0 = "Niv_Gr_1"
    variable_1 = "Niv_Gr_2"
    variable_2 = "Niv_Gr_3"
    df = df.filter(
            pl.col("Niv_Gr_1") == nivel_1,
        ).group_by(variable_0, variable_1
        ).agg(
            pl.col(variable_0).len().alias("N_Variables"),
            pl.col(variable_2).n_unique().alias("N_Niv_Gr_2")
        ).sort(["N_Variables", "N_Niv_Gr_2"], descending=[True, True])
    print(str(df["N_Variables"].sum()) + " variables")
    print(str(df["Niv_Gr_1"].len()) + " grupos")
    print(str(df["N_Niv_Gr_2"].sum()) + " subgrupos")
    return df

def res_nivel_3(nivel_1, nivel_2, variable_2):
    df = save_variables_vscode()
    variable_0 = "Niv_Gr_1"
    variable_1 = "Niv_Gr_2"
    df = df.filter(
            pl.col("Niv_Gr_1") == nivel_1,
            pl.col("Niv_Gr_2") == nivel_2
        ).group_by(
            [variable_0, variable_1, variable_2]
        ).agg(
            pl.col("Niv_Gr_2").len().alias("N_Variables"),
        ).sort("N_Variables", descending=True)
    print(str(len(df)) + " subgrupos")
    print(str(df["N_Variables"].sum()) + " variables")
    return df

def res_nivel_4(nivel_1, nivel_2, variable_2, def_variable_2, variable_3):
    df = save_variables_vscode()
    variable_0 = "Niv_Gr_1"
    variable_1 = "Niv_Gr_2"
    df = df.filter(
            pl.col("Niv_Gr_1") == nivel_1,
            pl.col("Niv_Gr_2") == nivel_2,
            pl.col(variable_2) == def_variable_2,
        ).group_by(
            [variable_0, variable_1, variable_2, variable_3]
        ).agg(
            pl.col(variable_3).len().alias("N_Variables"),
        ).sort("N_Variables", descending=True)
    return df

def res_nivel_5(
    nivel_1, nivel_2,
    variable_2, def_variable_2,
    variable_3, variable_4):
    df = save_variables_vscode()
    variable_0 = "Niv_Gr_1"
    variable_1 = "Niv_Gr_2"
    df = df.filter(
            pl.col("Niv_Gr_1") == nivel_1,
            pl.col("Niv_Gr_2") == nivel_2,
            pl.col(variable_2) == def_variable_2,
        ).group_by(
            [variable_0, variable_1, variable_2, variable_3, variable_4]
        ).agg(
            pl.col(variable_4).len().alias("N_Variables"),
        ).sort("N_Variables", descending=True)
    return df

def res_nivel_6(
    nivel_1, nivel_2,
    variable_2, def_variable_2,
    variable_3, variable_4, variable_5):
    df = save_variables_vscode()
    variable_0 = "Niv_Gr_1"
    variable_1 = "Niv_Gr_2"
    df = df.filter(
            pl.col("Niv_Gr_1") == nivel_1,
            pl.col("Niv_Gr_2") == nivel_2,
            pl.col(variable_2) == def_variable_2,
        ).group_by(
            [variable_0, variable_1, variable_2, variable_3, variable_4, variable_5]
        ).agg(
            pl.col(variable_5).len().alias("N_Variables"),
        ).sort("N_Variables", descending=True)
    return df

def res_nivel_7(
    nivel_1, nivel_2,
    variable_2, def_variable_2,
    variable_3, variable_4, variable_5, variable_6):
    df = save_variables_vscode()
    variable_0 = "Niv_Gr_1"
    variable_1 = "Niv_Gr_2"
    df = df.filter(
            pl.col("Niv_Gr_1") == nivel_1,
            pl.col("Niv_Gr_2") == nivel_2,
            pl.col(variable_2) == def_variable_2,
        ).group_by(
            [variable_0, variable_1, variable_2, variable_3, variable_4, variable_5, variable_6]
        ).agg(
            pl.col(variable_5).len().alias("N_Variables"),
        ).sort("N_Variables", descending=True)
    return df

# print("Prueba de ingreso efectivo de funciones")
