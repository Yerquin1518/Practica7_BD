# ========================================================
# PRÁCTICA 7: Dashboard de Ventas (Superstore) con Streamlit
# Lee los CSV exportados desde PySpark (carpeta salida_practica7)
# ========================================================

from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="Dashboard de Ventas", page_icon="📊", layout="wide")

# -----------------------------------------------------------------------------
# Carga de datos
# -----------------------------------------------------------------------------
BASE = Path(__file__).parent
CARPETAS = [BASE / "salida_practica7", BASE / "data", BASE]


@st.cache_data
def cargar(nombre: str) -> pd.DataFrame:
    for carpeta in CARPETAS:
        ruta = carpeta / f"{nombre}.csv"
        if ruta.exists():
            return pd.read_csv(ruta)
    st.error(f"No se encontró '{nombre}.csv'. Súbelo a la carpeta 'salida_practica7' del repositorio.")
    st.stop()


totales = cargar("ventas_totales")
region = cargar("ventas_region")
estado = cargar("ventas_estado")
categoria = cargar("ventas_categoria")
subcategoria = cargar("ventas_subcategoria")
top10_clientes = cargar("top10_clientes")
top5_productos = cargar("top5_productos")
tiempo = cargar("ventas_tiempo")

ID_ESTUDIANTE = int(totales["id_estudiante"].iloc[0])

# Abreviaturas para el mapa de EE.UU.
ABREV = {
    "Alabama": "AL", "Alaska": "AK", "Arizona": "AZ", "Arkansas": "AR", "California": "CA",
    "Colorado": "CO", "Connecticut": "CT", "Delaware": "DE", "District of Columbia": "DC",
    "Florida": "FL", "Georgia": "GA", "Hawaii": "HI", "Idaho": "ID", "Illinois": "IL",
    "Indiana": "IN", "Iowa": "IA", "Kansas": "KS", "Kentucky": "KY", "Louisiana": "LA",
    "Maine": "ME", "Maryland": "MD", "Massachusetts": "MA", "Michigan": "MI",
    "Minnesota": "MN", "Mississippi": "MS", "Missouri": "MO", "Montana": "MT",
    "Nebraska": "NE", "Nevada": "NV", "New Hampshire": "NH", "New Jersey": "NJ",
    "New Mexico": "NM", "New York": "NY", "North Carolina": "NC", "North Dakota": "ND",
    "Ohio": "OH", "Oklahoma": "OK", "Oregon": "OR", "Pennsylvania": "PA",
    "Rhode Island": "RI", "South Carolina": "SC", "South Dakota": "SD", "Tennessee": "TN",
    "Texas": "TX", "Utah": "UT", "Vermont": "VT", "Virginia": "VA", "Washington": "WA",
    "West Virginia": "WV", "Wisconsin": "WI", "Wyoming": "WY",
}
estado["codigo"] = estado["State"].map(ABREV)

# -----------------------------------------------------------------------------
# Encabezado con el id_estudiante bien visible
# -----------------------------------------------------------------------------
st.title(f"📊 Dashboard de Ventas — ID Estudiante: {ID_ESTUDIANTE}")
st.caption("Práctica 7 · Analítica Empresarial y Dashboards con PySpark · Superstore Sales Dataset")

# -----------------------------------------------------------------------------
# Filtro lateral de región (afecta al mapa/barras por estado)
# -----------------------------------------------------------------------------
st.sidebar.header("Filtros")
st.sidebar.markdown(f"**ID Estudiante:** {ID_ESTUDIANTE}")
anios = sorted(tiempo["Year"].unique())
rango = st.sidebar.select_slider("Rango de años (gráfico de tiempo)",
                                 options=anios, value=(anios[0], anios[-1]))
cats_sel = st.sidebar.multiselect("Categorías (subcategorías)",
                                  options=sorted(subcategoria["Category"].unique()),
                                  default=sorted(subcategoria["Category"].unique()))

# -----------------------------------------------------------------------------
# Tarjetas (indicadores)
# -----------------------------------------------------------------------------
ventas_total = float(totales["ventas_totales"].iloc[0])
mejor_prod = top5_productos.sort_values("ventas_totales", ascending=False).iloc[0]
mejor_region = region.sort_values("ventas_totales", ascending=False).iloc[0]
mejor_cliente = top10_clientes.sort_values("total_gastado", ascending=False).iloc[0]

c1, c2, c3, c4 = st.columns(4)
c1.metric("💰 Ventas totales", f"${ventas_total:,.0f}")
c2.metric("🏆 Producto #1", mejor_prod["Product Name"][:28],
          f"${mejor_prod['ventas_totales']:,.0f}", delta_color="off")
c3.metric("🌎 Mejor región", mejor_region["Region"],
          f"${mejor_region['ventas_totales']:,.0f}", delta_color="off")
c4.metric("👤 Mejor cliente", mejor_cliente["Customer Name"],
          f"${mejor_cliente['total_gastado']:,.0f}", delta_color="off")

st.divider()

# -----------------------------------------------------------------------------
# Fila 1: mapa por estado + barras por región
# -----------------------------------------------------------------------------
col_mapa, col_region = st.columns([3, 2])

with col_mapa:
    st.subheader("Ventas por Estado")
    datos_mapa = estado.dropna(subset=["codigo"])
    fig_mapa = px.choropleth(
        datos_mapa, locations="codigo", locationmode="USA-states", scope="usa",
        color="ventas_totales", hover_name="State",
        color_continuous_scale="Blues",
        labels={"ventas_totales": "Ventas"},
    )
    fig_mapa.update_layout(margin=dict(l=0, r=0, t=0, b=0))
    st.plotly_chart(fig_mapa, width="stretch")

with col_region:
    st.subheader("Ventas por Región")
    fig_region = px.bar(region.sort_values("ventas_totales"), x="ventas_totales", y="Region",
                        orientation="h", text_auto=".3s",
                        labels={"ventas_totales": "Ventas", "Region": ""})
    fig_region.update_layout(margin=dict(l=0, r=0, t=0, b=0))
    st.plotly_chart(fig_region, width="stretch")

# -----------------------------------------------------------------------------
# Fila 2: categoría / subcategoría + comportamiento en el tiempo
# -----------------------------------------------------------------------------
col_cat, col_tiempo = st.columns(2)

with col_cat:
    st.subheader("Ventas por Categoría y Sub-Categoría")
    sub = subcategoria[subcategoria["Category"].isin(cats_sel)]
    fig_sub = px.bar(sub.sort_values("ventas_totales"), x="ventas_totales", y="Sub-Category",
                     color="Category", orientation="h",
                     labels={"ventas_totales": "Ventas", "Sub-Category": ""})
    fig_sub.update_layout(margin=dict(l=0, r=0, t=0, b=0), legend_title_text="")
    st.plotly_chart(fig_sub, width="stretch")

with col_tiempo:
    st.subheader("Ventas en el tiempo")
    t = tiempo[(tiempo["Year"] >= rango[0]) & (tiempo["Year"] <= rango[1])].copy()
    t["Fecha"] = pd.to_datetime(dict(year=t["Year"], month=t["Month"], day=1))
    fig_t = px.line(t.sort_values("Fecha"), x="Fecha", y="ventas_totales", markers=True,
                    labels={"ventas_totales": "Ventas", "Fecha": ""})
    fig_t.update_layout(margin=dict(l=0, r=0, t=0, b=0))
    st.plotly_chart(fig_t, width="stretch")

# -----------------------------------------------------------------------------
# Fila 3: Top 5 productos y Top 10 clientes
# -----------------------------------------------------------------------------
col_prod, col_cli = st.columns(2)

with col_prod:
    st.subheader("Top 5 Productos")
    fig_p = px.bar(top5_productos.sort_values("ventas_totales"), x="ventas_totales",
                   y="Product Name", orientation="h", text_auto=".3s",
                   labels={"ventas_totales": "Ventas", "Product Name": ""})
    fig_p.update_layout(margin=dict(l=0, r=0, t=0, b=0))
    st.plotly_chart(fig_p, width="stretch")

with col_cli:
    st.subheader("Top 10 Clientes")
    fig_c = px.bar(top10_clientes.sort_values("total_gastado"), x="total_gastado",
                   y="Customer Name", orientation="h", text_auto=".3s",
                   labels={"total_gastado": "Total gastado", "Customer Name": ""})
    fig_c.update_layout(margin=dict(l=0, r=0, t=0, b=0))
    st.plotly_chart(fig_c, width="stretch")

# -----------------------------------------------------------------------------
# Hipótesis (si están los CSV de la Parte C)
# -----------------------------------------------------------------------------
with st.expander("🔎 Hipótesis: segmento y categoría en la región West"):
    try:
        h_cat = cargar("hipotesis_west_categoria")
        h_seg = cargar("hipotesis_west_segmento")
        a, b = st.columns(2)
        a.plotly_chart(px.pie(h_cat, names="Category", values="ventas",
                              title="West por Categoría"), width="stretch")
        b.plotly_chart(px.pie(h_seg, names="Segment", values="ventas",
                              title="West por Segmento"), width="stretch")
    except Exception:
        st.info("Agrega los CSV de la hipótesis para ver esta sección.")

st.divider()
st.caption(f"ID Estudiante: {ID_ESTUDIANTE} · Datos procesados con Apache Spark (PySpark)")
