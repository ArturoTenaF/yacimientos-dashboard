# =========================================================
# Dashboard Técnico de Producción y Reservas
# Campos Petroleros de México
# Autor: Arturo Tena Franco
# Fuente: SIH Hidrocarburos / CNH / SENER
# =========================================================

from pathlib import Path
import pandas as pd
import numpy as np
import plotly.express as px

# =========================================================
# CONFIGURACIÓN DE RUTAS
# =========================================================

PROJECT_DIR = Path(__file__).resolve().parents[1]

DATA_DIR = PROJECT_DIR / "data"
OUTPUT_DIR = PROJECT_DIR / "dashboard"

OUTPUT_DIR.mkdir(exist_ok=True)

PROD_FILE = DATA_DIR / "PRODUCCION_CAMPOS.csv"
RES_FILE = DATA_DIR / "RESERVAS_CAMPO.csv"

OUTPUT_HTML = OUTPUT_DIR / "dashboard_yacimientos_mexico.html"

for csv_file in (PROD_FILE, RES_FILE):
    if not csv_file.exists():
        raise FileNotFoundError(
            f"No se encontro el archivo CSV requerido: {csv_file}"
        )

# =========================================================
# CARGA DE ARCHIVOS
# =========================================================

print("Cargando archivos...")

prod_raw = pd.read_csv(
    PROD_FILE,
    encoding="latin1",
    header=None,
    low_memory=False
)

res_raw = pd.read_csv(
    RES_FILE,
    encoding="latin1",
    header=None,
    low_memory=False
)

# =========================================================
# LIMPIEZA DE PRODUCCIÓN
# =========================================================

print("Procesando producción...")

prod = prod_raw.iloc[11:].copy()

prod.columns = prod.iloc[0]
prod = prod.iloc[1:].copy()

prod["FECHA"] = pd.to_datetime(
    prod["FECHA"],
    format="%m/%Y",
    errors="coerce"
)

num_prod = [
    "HIDROCARBUROS_LIQUIDOS_MBD",
    "PETROLEO_MBD",
    "CONDENSADO_MBD",
    "GAS_ASOC_MMPCD",
    "GAS_NASOC_MMPCD",
    "NITROGENO_MMPCD",
    "AGUA_MBD"
]

for col in num_prod:
    prod[col] = pd.to_numeric(prod[col], errors="coerce")

# =========================================================
# LIMPIEZA DE RESERVAS
# =========================================================

print("Procesando reservas...")

res = res_raw.iloc[10:].copy()

res.columns = res.iloc[0]
res = res.iloc[1:].copy()

res["FECHA"] = pd.to_datetime(
    res["FECHA"],
    format="%d/%m/%Y",
    errors="coerce"
)

num_res = [
    "VOLUMEN_ORIGINAL_PETROLEO_MMB",
    "VOLUMEN_ORIGINAL_GAS_MMMPC",
    "PETROLEO_CRUDO_EQUIVALENTE_MMBPCE",
    "PETROLEO_MMB",
    "GAS_MMMPC",
    "CONDENSADO_MMB",
    "LIQUIDOS_PLANTA_MMB",
    "GAS_SECO_MMMPC"
]

for col in num_res:
    res[col] = pd.to_numeric(res[col], errors="coerce")

# =========================================================
# FECHAS MÁS RECIENTES
# =========================================================

latest_prod_date = prod["FECHA"].max()
latest_res_date = res["FECHA"].max()

prod_latest = prod[prod["FECHA"] == latest_prod_date].copy()

res_latest = res[res["FECHA"] == latest_res_date].copy()

# =========================================================
# KPIs NACIONALES
# =========================================================

print("Calculando KPIs...")

kpi_petroleo = round(
    prod_latest["PETROLEO_MBD"].sum(),
    2
)

kpi_gas = round(
    prod_latest["GAS_ASOC_MMPCD"].sum()
    + prod_latest["GAS_NASOC_MMPCD"].sum(),
    2
)

kpi_reservas_1p = round(
    res_latest[
        res_latest["CATEGORIA"] == "1P"
    ]["PETROLEO_MMB"].sum(),
    2
)

total_campos = prod_latest["CAMPO_OFICIAL"].nunique()

# =========================================================
# TOP CAMPOS PRODUCTORES
# =========================================================

top_prod = (
    prod_latest
    .groupby("CAMPO_OFICIAL")["PETROLEO_MBD"]
    .sum()
    .sort_values(ascending=False)
    .head(15)
    .reset_index()
)

# =========================================================
# TOP CAMPOS POR RESERVAS
# =========================================================

top_res = (
    res_latest[
        res_latest["CATEGORIA"] == "1P"
    ]
    .groupby("CAMPO_OFICIAL")["PETROLEO_MMB"]
    .sum()
    .sort_values(ascending=False)
    .head(15)
    .reset_index()
)

# =========================================================
# RESERVAS POR CUENCA
# =========================================================

cuenca_res = (
    res_latest[
        res_latest["CATEGORIA"] == "1P"
    ]
    .groupby("CUENCA")["PETROLEO_MMB"]
    .sum()
    .sort_values(ascending=False)
    .reset_index()
)

# =========================================================
# HISTÓRICO NACIONAL
# =========================================================

hist_prod = (
    prod
    .groupby("FECHA")["PETROLEO_MBD"]
    .sum()
    .reset_index()
    .sort_values("FECHA")
)

# =========================================================
# GRÁFICAS
# =========================================================

print("Generando gráficas...")

fig_hist = px.line(
    hist_prod,
    x="FECHA",
    y="PETROLEO_MBD",
    title="Producción Nacional de Petróleo"
)

fig_top_prod = px.bar(
    top_prod,
    x="PETROLEO_MBD",
    y="CAMPO_OFICIAL",
    orientation="h",
    title="Top 15 Campos Productores"
)

fig_top_prod.update_layout(
    yaxis={"categoryorder": "total ascending"}
)

fig_top_res = px.bar(
    top_res,
    x="PETROLEO_MMB",
    y="CAMPO_OFICIAL",
    orientation="h",
    title="Top 15 Campos por Reservas 1P"
)

fig_top_res.update_layout(
    yaxis={"categoryorder": "total ascending"}
)

fig_cuenca = px.pie(
    cuenca_res.head(10),
    names="CUENCA",
    values="PETROLEO_MMB",
    title="Reservas 1P por Cuenca"
)

# =========================================================
# GENERACIÓN DEL DASHBOARD HTML
# =========================================================

print("Construyendo dashboard HTML...")

html = f"""
<!DOCTYPE html>
<html lang="es">

<head>
<meta charset="UTF-8">
<title>Dashboard Técnico de Yacimientos México</title>

<script src="https://cdn.plot.ly/plotly-2.35.2.min.js"></script>

<style>

body {{
    margin: 0;
    background: #0f172a;
    color: white;
    font-family: Arial, sans-serif;
}}

.header {{
    background: #111827;
    padding: 30px;
    border-bottom: 3px solid #16a34a;
}}

.header h1 {{
    margin: 0;
    font-size: 34px;
}}

.header p {{
    color: #cbd5e1;
}}

.grid {{
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(250px,1fr));
    gap: 20px;
    padding: 20px;
}}

.card {{
    background: #1e293b;
    padding: 20px;
    border-radius: 14px;
}}

.kpi {{
    font-size: 34px;
    font-weight: bold;
    margin-top: 10px;
}}

.section {{
    background: #1e293b;
    margin: 20px;
    padding: 20px;
    border-radius: 14px;
}}

.footer {{
    text-align: center;
    padding: 30px;
    color: #94a3b8;
}}

.small {{
    color: #94a3b8;
    font-size: 13px;
}}

</style>
</head>

<body>

<div class="header">

<h1>
Dashboard de Producción y Reservas
de Campos Petroleros de México
</h1>

<p>
Análisis técnico realizado por Arturo Tena Franco<br>
Fuente pública: SIH Hidrocarburos / CNH / SENER
</p>

</div>

<div class="grid">

<div class="card">
<div>Producción Nacional de Petróleo</div>
<div class="kpi">{kpi_petroleo:,.2f} Mbd</div>
<div class="small">Último corte disponible</div>
</div>

<div class="card">
<div>Producción Nacional de Gas</div>
<div class="kpi">{kpi_gas:,.2f} MMpcd</div>
<div class="small">Gas asociado + no asociado</div>
</div>

<div class="card">
<div>Reservas Probadas 1P</div>
<div class="kpi">{kpi_reservas_1p:,.2f} MMb</div>
<div class="small">Reservas nacionales</div>
</div>

<div class="card">
<div>Campos Analizados</div>
<div class="kpi">{total_campos}</div>
<div class="small">Campos activos</div>
</div>

</div>

<div class="section">
{fig_hist.to_html(full_html=False, include_plotlyjs=False)}
</div>

<div class="section">
{fig_top_prod.to_html(full_html=False, include_plotlyjs=False)}
</div>

<div class="section">
{fig_top_res.to_html(full_html=False, include_plotlyjs=False)}
</div>

<div class="section">
{fig_cuenca.to_html(full_html=False, include_plotlyjs=False)}
</div>

<div class="section">

<h2>Interpretación Ingenieril</h2>

<ul>
<li>
Las Cuencas del Sureste continúan dominando
las reservas nacionales.
</li>

<li>
La producción nacional sigue altamente
concentrada en activos offshore.
</li>

<li>
La tendencia histórica muestra una
declinación estructural típica de campos maduros.
</li>

<li>
La reposición de reservas continúa siendo uno
de los principales retos del sistema petrolero mexicano.
</li>

<li>
La dependencia de campos gigantes sigue siendo crítica
para la estabilidad productiva nacional.
</li>
</ul>

<p class="small">
Porque nada representa mejor la ingeniería petrolera mexicana
que intentar sostener millones de barriles diarios
con campos maduros, presupuesto limitado
y 14 juntas para aprobar un Excel.
</p>

</div>

<div class="footer">
Dashboard Técnico de Yacimientos México · Arturo Tena Franco · 2026
</div>

</body>
</html>
"""

# =========================================================
# EXPORTACIÓN
# =========================================================

OUTPUT_HTML.write_text(
    html,
    encoding="utf-8"
)

print()
print("======================================")
print("Dashboard generado correctamente")
print("======================================")
print(f"Archivo: {OUTPUT_HTML}")
print()

print("KPIs Nacionales")
print("-----------------------------")
print(f"Petróleo : {kpi_petroleo:,.2f} Mbd")
print(f"Gas      : {kpi_gas:,.2f} MMpcd")
print(f"Reservas : {kpi_reservas_1p:,.2f} MMb")
print(f"Campos   : {total_campos}")
print()

print("Proceso terminado.")
