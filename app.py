"""¿Dónde abrir primero una guardería en Yucatán?
Proyecto final · Big Data · Universidad Marista de Mérida
"""
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

# ----------------------------------------------------------------------------
# EDITEN AQUÍ: nombres de los integrantes
# ----------------------------------------------------------------------------
INTEGRANTES = ["Daniela Novelo", "Itzel Torres"]

st.set_page_config(page_title="Guarderías en Yucatán", page_icon="🧸", layout="wide")


BASE = Path(__file__).resolve().parent


def ruta(nombre):
    """Busca el CSV en data/ o junto a app.py, para que funcione como sea que se subió a GitHub."""
    for p in [BASE / "data" / nombre, BASE / nombre, *BASE.rglob(nombre)]:
        if p.exists():
            return p
    st.error(
        f"No encuentro el archivo **{nombre}**. Revisen en GitHub que esté en la carpeta `data` "
        "junto a `app.py`, o en la misma carpeta que `app.py`."
    )
    st.stop()


@st.cache_data
def cargar():
    m = pd.read_csv(ruta("guarderias_municipios_yucatan.csv"), dtype={"cve_mun": str})
    g = pd.read_csv(ruta("guarderias_yucatan_denue.csv"), dtype={"cve_mun": str})
    return m, g


mun, guard = cargar()

# ----------------------------------------------------------------------------
# Controles (barra lateral)
# ----------------------------------------------------------------------------
st.sidebar.header("Escenario")
edad = st.sidebar.radio(
    "¿Qué niños cuentan como demanda?",
    ["0 a 5 años", "Solo 0 a 2 años (los de 3 a 5 suelen ir a preescolar)"],
)
ajustar = st.sidebar.toggle(
    "Ajustar por mujeres que trabajan", value=True,
    help="Multiplica los niños por la tasa de participación laboral femenina del municipio.",
)
sector = st.sidebar.selectbox(
    "Guarderías existentes que se restan",
    ["Todas (públicas y privadas)", "Solo públicas", "Solo privadas"],
)
excluir_metro = st.sidebar.checkbox(
    "Excluir la zona metropolitana de Mérida",
    help="13 municipios del Decreto 165/2026. Úsenlo para ver la prioridad en el interior del estado.",
)
top_n = st.sidebar.slider("Municipios en la gráfica", 5, 30, 10)

st.sidebar.divider()
st.sidebar.markdown("**Equipo**")
for n in INTEGRANTES:
    st.sidebar.markdown(f"- {n}")

# ----------------------------------------------------------------------------
# Cálculo del índice según el escenario
# ----------------------------------------------------------------------------
df = mun.copy()
df["demanda"] = df["ninos_0a5"] if edad.startswith("0 a 5") else df["ninos_0a2"]
if ajustar:
    df["demanda"] = (df["demanda"] * df["tasa_participacion_laboral_fem"]).round(0)
df["oferta"] = {
    "Todas (públicas y privadas)": df["guarderias_total"],
    "Solo públicas": df["guarderias_publicas"],
    "Solo privadas": df["guarderias_privadas"],
}[sector]
# +1 para que los municipios sin guardería no queden como división entre cero
df["indice"] = (df["demanda"] / (df["oferta"] + 1)).round(1)
if excluir_metro:
    df = df[~df["zona_metropolitana_merida"]]
df = df.sort_values("indice", ascending=False).reset_index(drop=True)
df["lugar"] = df.index + 1
top = df.iloc[0]

# ----------------------------------------------------------------------------
# Encabezado y recomendación
# ----------------------------------------------------------------------------
st.title("¿Dónde abrir primero una guardería en Yucatán?")
st.caption(
    "Para: Gobierno del Estado de Yucatán (programa de estancias infantiles). "
    "Criterio: necesidad no atendida = niños pequeños con mamá que trabaja por cada guardería existente."
)

st.success(
    "**Recomendación:** abrir la primera estancia infantil pública en **Kanasín**, que tiene "
    "14,511 niños de 0 a 5 años y una sola guardería registrada; en el interior del estado, "
    "la siguiente prioridad es **Chemax** (5,066 niños y ninguna guardería)."
)

st.info(
    f"Con el escenario que elegiste, el municipio con mayor necesidad es **{top.municipio}**: "
    f"{int(top.demanda):,} niños en la demanda y {int(top.oferta)} guardería(s)."
)

# ----------------------------------------------------------------------------
# Números clave
# ----------------------------------------------------------------------------
c1, c2, c3, c4 = st.columns(4)
c1.metric("Niños de 0 a 5 años en Kanasín", f"{int(mun.loc[mun.municipio == 'Kanasín', 'ninos_0a5'].iloc[0]):,}")
c2.metric("Guarderías en Kanasín", int(mun.loc[mun.municipio == "Kanasín", "guarderias_total"].iloc[0]))
c3.metric("Municipios sin ninguna guardería", f"{int(mun.sin_guarderia.sum())} de {len(mun)}")
c4.metric(
    "Guarderías del estado en Mérida",
    f"{mun.loc[mun.municipio == 'Mérida', 'guarderias_total'].iloc[0] / mun.guarderias_total.sum():.0%}",
)

# ----------------------------------------------------------------------------
# Mapa y ranking
# ----------------------------------------------------------------------------
col_mapa, col_bar = st.columns([3, 2])

with col_mapa:
    st.subheader("Mapa de necesidad")
    fig_map = px.scatter_map(
        df, lat="lat", lon="lon", size="demanda", color="indice",
        color_continuous_scale="OrRd", size_max=40, zoom=6.6,
        center={"lat": 20.8, "lon": -89.0}, hover_name="municipio",
        hover_data={"demanda": ":,.0f", "oferta": True, "indice": ":,.1f", "lat": False, "lon": False},
        labels={"indice": "Índice", "demanda": "Niños (demanda)", "oferta": "Guarderías"},
        height=520,
    )
    if st.checkbox("Mostrar cada guardería existente", value=True):
        filtro = {"Solo públicas": "Público", "Solo privadas": "Privado"}.get(sector)
        gg = guard if filtro is None else guard[guard.sector == filtro]
        fig_map.add_scattermap(
            lat=gg.latitud, lon=gg.longitud, mode="markers",
            marker=dict(size=6, color="#1f4e79"), name="Guardería (DENUE)",
            text=gg.nom_estab + " · " + gg.sector, hoverinfo="text",
        )
    fig_map.update_layout(margin=dict(l=0, r=0, t=0, b=0), map_style="carto-positron",
                          legend=dict(yanchor="bottom", y=0.01, xanchor="left", x=0.01))
    st.plotly_chart(fig_map, width="stretch")
    st.caption("Cada círculo es un municipio (ubicado en su cabecera): más grande = más niños; más rojo = mayor necesidad.")

with col_bar:
    st.subheader(f"Los {top_n} municipios con mayor necesidad")
    fig_bar = px.bar(
        df.head(top_n).iloc[::-1], x="indice", y="municipio", orientation="h",
        text="indice", labels={"indice": "Niños por guardería (+1)", "municipio": ""},
        color_discrete_sequence=["#c0392b"], height=520,
    )
    fig_bar.update_traces(texttemplate="%{text:,.0f}", textposition="outside")
    fig_bar.update_layout(margin=dict(l=0, r=30, t=0, b=0))
    fig_bar.update_xaxes(range=[0, df["indice"].head(top_n).max() * 1.22])
    st.plotly_chart(fig_bar, width="stretch")

# ----------------------------------------------------------------------------
# Comparador
# ----------------------------------------------------------------------------
st.subheader("Compara municipios")
default = [m for m in ["Kanasín", "Chemax", "Mérida", "Umán"] if m in df.municipio.values]
sel = st.multiselect("Elige municipios", df.municipio.tolist(), default=default)
cols = {
    "lugar": "Lugar", "municipio": "Municipio", "poblacion_total": "Población",
    "ninos_0a2": "Niños 0-2", "ninos_3a5": "Niños 3-5",
    "tasa_participacion_laboral_fem": "Mujeres que trabajan",
    "guarderias_publicas": "Guarderías públicas", "guarderias_privadas": "Guarderías privadas",
    "demanda": "Demanda (escenario)", "indice": "Índice",
}
st.dataframe(
    df[df.municipio.isin(sel)][list(cols)].rename(columns=cols),
    hide_index=True, width="stretch",
    column_config={"Mujeres que trabajan": st.column_config.NumberColumn(format="percent")},
)

with st.expander("Ver la tabla completa de los municipios"):
    st.dataframe(df[list(cols)].rename(columns=cols), hide_index=True, width="stretch")
    st.download_button("Descargar CSV", df.to_csv(index=False).encode("utf-8"),
                       "ranking_guarderias_yucatan.csv", "text/csv")

# ----------------------------------------------------------------------------
# Método, fuentes y límites
# ----------------------------------------------------------------------------
st.divider()
a, b = st.columns(2)
with a:
    st.subheader("Cómo se calcula")
    st.markdown(
        """
**Índice de necesidad = (niños × tasa de participación laboral femenina) ÷ (guarderías + 1)**

- *Niños*: población de 0 a 5 años (o solo de 0 a 2, según el escenario).
- *Tasa de participación laboral femenina*: mujeres económicamente activas ÷ mujeres de 12 años y más.
- *Guarderías*: establecimientos con código SCIAN 624411 (privadas) y 624412 (públicas).
- Se suma 1 a las guarderías para poder comparar los municipios que no tienen ninguna.
"""
    )
    st.subheader("Fuentes")
    st.markdown(
        """
- **INEGI, Directorio Estadístico Nacional de Unidades Económicas (DENUE)**, descarga de Yucatán
  (establecimientos dados de alta hasta abril de 2026).
  [inegi.org.mx/app/descarga](https://www.inegi.org.mx/app/descarga/?ti=6)
- **INEGI, Censo de Población y Vivienda 2020, Principales resultados por localidad (ITER)**, Yucatán.
  [inegi.org.mx/app/scitel](https://www.inegi.org.mx/app/scitel/Default?ev=9)
- **Zona Metropolitana de Mérida**: Decreto 165/2026, Diario Oficial del Estado de Yucatán (20 de febrero de 2026).

Datos abiertos. Se eliminaron teléfonos, correos, páginas web, razones sociales y direcciones.
"""
    )
with b:
    st.subheader("Límites de este análisis")
    st.markdown(
        """
1. **Kanasín está pegado a Mérida.** Muchas mamás de Kanasín trabajan en Mérida y podrían usar
   guarderías de allá, así que la necesidad real puede ser menor.
2. **Se cuentan establecimientos, no lugares.** Una guardería del IMSS con 200 niños pesa lo mismo
   que una estancia de 15.
3. **Los niños son de 2020 y las guarderías de 2026.** La población infantil pudo cambiar en seis años.
4. **Los de 3 a 5 años suelen ir a preescolar.** Por eso la app permite el escenario de 0 a 2 años.
5. **No se ve el cuidado informal** (abuelas, vecinas, cuidadoras sin registro), muy común en el interior.

**Dato que pediríamos para decidir mejor:** cuántos lugares tiene cada guardería (IMSS, ISSSTE, DIF)
y en qué municipio trabajan las mamás de Kanasín.
"""
    )

st.caption("Integrantes: " + ", ".join(INTEGRANTES) + " · Big Data · Universidad Marista de Mérida")
