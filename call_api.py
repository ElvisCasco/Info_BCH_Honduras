import urllib.request, json
import plotly.express as px
import polars as pl
import os
import subprocess

from IPython.display import Markdown
from tabulate import tabulate

file_path = os.path.dirname(__file__)

# La clave se lee desde secrets/clave.txt (archivo ignorado por git).
# Si no existe, copie secrets/clave.example.txt como secrets/clave.txt y
# reemplace su contenido con la clave proporcionada por el BCH
# (regístrese en https://bchapi-am.developer.azure-api.net/ para obtenerla).
# clave_asignada = "REEMPLAZAR_CON_SU_CLAVE_BCH" #Favor ingresar la clave proporcionada.
_archivo_clave = os.path.join(file_path, "secrets", "clave.txt")
if not os.path.isfile(_archivo_clave):
    raise FileNotFoundError(
        f"No se encontró {_archivo_clave}. "
        "Cree el archivo con su clave personal de la API del BCH "
        "(ver secrets/README.md)."
    )
with open(_archivo_clave, "r", encoding="utf-8") as _f:
    clave_asignada = _f.read().strip()
if not clave_asignada or clave_asignada == "REEMPLAZAR_CON_SU_CLAVE_BCH":
    raise ValueError(
        f"El archivo {_archivo_clave} está vacío o contiene el valor de "
        "ejemplo. Reemplácelo con su clave personal de la API del BCH."
    )

# file_path ya está definido más arriba.
# file_path = os.getcwd()
exec(open(file_path + "/functions/bch_api.py").read())

# Obtener los grupos
# dfmeta = get_groups_vscode()
dfmeta = get_groups()
print(dfmeta.head())

# Guardar grupos en un archivo
# res_grupo = save_groups_vscode()
res_grupo = save_groups()
print(res_grupo)

# Obtener listado de las variables
# df_all = save_variables_vscode()
df_all = save_variables()
print(df_all)

# Obtener dataframe y gráfico de una variable
Id = 204
df = get_df(Id)
get_plot(Id)
df.columns
df.write_csv(
    file_path + "/api/data.csv",
    separator=";")
print(df)

# Obtener dataframe y gráfico de varias variables
# Id = [1,2,3]
# Id = [6282,204,1]
# Id = [608,609,610]
Id = [204,205,206]


df = get_df(Id[0])
for i in range(1,len(Id)):
    df = df.join(
        get_df(Id[i]), 
        left_on=['Fecha'], 
        right_on=['Fecha'], 
        how='left')
df.write_csv(
    file_path + "/api/data.csv",
    separator=";")
print(df)