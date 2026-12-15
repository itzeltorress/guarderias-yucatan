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

st.set_page_config(page_title="Guarderías en Yucatán", page_icon="🧸", layout="wide",
                   initial_sidebar_state="expanded")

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

EDADES = ["Niños de 0 a 5 años", "Solo bebés de 0 a 2 años"]
SECTORES = ["Todas", "Solo públicas", "Solo privadas"]


def calcular(datos, edad, ajustar, sector, excluir_metro, nuevas):
    """Calcula el índice de necesidad y el ranking para un escenario."""
    df = datos.copy()
    df["demanda"] = df["ninos_0a5"] if edad == EDADES[0] else df["ninos_0a2"]
    if ajustar:
        df["demanda"] = (df["demanda"] * df["tasa_participacion_laboral_fem"]).round(0)
    df["existentes"] = {
        "Todas": df["guarderias_total"],
        "Solo públicas": df["guarderias_publicas"],
        "Solo privadas": df["guarderias_privadas"],
    }[sector]
    df["nuevas"] = df["municipio"].map(nuevas).fillna(0).astype(int)
    df["oferta"] = df["existentes"] + df["nuevas"]
    # +1 para que los municipios sin guardería no queden como división entre cero
    df["indice"] = (df["demanda"] / (df["oferta"] + 1)).round(1)
    if excluir_metro:
        df = df[~df["zona_metropolitana_merida"]]
    df = df.sort_values("indice", ascending=False).reset_index(drop=True)
    df["lugar"] = df.index + 1
    return df


# Escenario base: el que usamos para nuestra recomendación
base = calcular(mun, EDADES[0], True, "Todas", False, {})
lugar_base = dict(zip(base.municipio, base.lugar))

if "nuevas" not in st.session_state:
    st.session_state.nuevas = {}

# ----------------------------------------------------------------------------
# Encabezado y nuestra recomendación (fija)
# ----------------------------------------------------------------------------
st.title("¿Dónde abrir primero una guardería en Yucatán?")
st.caption(
    "Para: Gobierno del Estado de Yucatán (programa de estancias infantiles). "
    "Criterio: necesidad no atendida = niños pequeños con mamá que trabaja por cada guardería existente."
)
st.success(
    "**Nuestra recomendación:** abrir la primera estancia infantil pública en **Kanasín**, que tiene "
    "14,511 niños de 0 a 5 años y una sola guardería registrada; en el interior del estado, "
    "la siguiente prioridad es **Chemax** (5,066 niños y ninguna guardería)."
)

# ----------------------------------------------------------------------------
# Paso 1: escenario
# ----------------------------------------------------------------------------
sb = st.sidebar
sb.header("① Cambia los supuestos")
sb.caption("¿La recomendación se sostiene si medimos la necesidad de otra forma?")
edad = sb.radio("¿Qué niños necesitan guardería?", EDADES,
                help="Los niños de 3 a 5 años suelen ir al preescolar.")
ajustar = sb.toggle("Solo niños con mamá que trabaja", value=True,
                    help="Multiplica los niños por la tasa de participación laboral femenina del municipio.")
sector = sb.radio("¿Qué guarderías ya existentes cuentan?", SECTORES,
                  help="Por ejemplo, si el programa solo compite con las guarderías públicas.")
excluir_metro = sb.toggle("Quitar la zona metropolitana de Mérida",
                          help="13 municipios del Decreto 165/2026. Sirve para ver la prioridad en el interior del estado.")

# ----------------------------------------------------------------------------
# Paso 2: simulador
# ----------------------------------------------------------------------------
sb.divider()
sb.header("② Simula abrir guarderías")
sb.caption("Abre una guardería en el municipio que elijas y mira quién se vuelve la siguiente prioridad.")

df_previo = calcular(mun, edad, ajustar, sector, excluir_metro, st.session_state.nuevas)
donde = sb.selectbox("Municipio", df_previo.municipio.tolist(), index=0,
                     help="Por defecto aparece el municipio con mayor necesidad en este momento.")


def abrir(municipio):
    st.session_state.nuevas[municipio] = st.session_state.nuevas.get(municipio, 0) + 1


def reiniciar():
    st.session_state.nuevas = {}


sb.button("➕ Abrir una guardería aquí", on_click=abrir, args=(donde,), width="stretch", type="primary")
sb.button("↺ Reiniciar simulación", on_click=reiniciar, width="stretch")

nuevas = st.session_state.nuevas
if nuevas:
    sb.write("**Guarderías nuevas simuladas:** " + ", ".join(f"{m} +{n}" for m, n in nuevas.items()))

sb.divider()
sb.header("③ Ajusta la vista")
mostrar_guard = sb.checkbox("Mostrar cada guardería en el mapa", value=True)
top_n = sb.slider("Municipios en la gráfica", 5, 30, 10)
sb.divider()
sb.markdown("**Equipo:** " + ", ".join(INTEGRANTES))

df = calcular(mun, edad, ajustar, sector, excluir_metro, nuevas)
top = df.iloc[0]

# ----------------------------------------------------------------------------
# Resultado del escenario
# ----------------------------------------------------------------------------
es_base = edad == EDADES[0] and ajustar and sector == "Todas" and not excluir_metro and not nuevas
podio = " → ".join(f"{i + 1}° {m}" for i, m in enumerate(df.municipio.head(3)))
frase = (
    f"Con estos supuestos, la {'siguiente' if nuevas else 'primera'} guardería debería abrirse en **{top.municipio}**: "
    f"{int(top.demanda):,} niños en la demanda y {int(top.oferta)} guardería(s). Orden de prioridad: {podio}."
)
if es_base:
    st.info("Este es nuestro escenario base. " + frase)
elif top.municipio == "Kanasín":
    st.info("✅ **La recomendación se sostiene.** " + frase)
else:
    st.warning(f"🔄 **Cambia la prioridad.** " + frase)

# ----------------------------------------------------------------------------
# Mapa y ranking
# ----------------------------------------------------------------------------
col_mapa, col_bar = st.columns([3, 2])

with col_mapa:
    fig_map = px.scatter_map(
        df, lat="lat", lon="lon", size="demanda", color="indice",
        color_continuous_scale="OrRd", size_max=40, zoom=6.6,
        center={"lat": 20.8, "lon": -89.0}, hover_name="municipio",
        hover_data={"demanda": ":,.0f", "oferta": True, "indice": ":,.1f", "lat": False, "lon": False},
        labels={"indice": "Índice", "demanda": "Niños (demanda)", "oferta": "Guarderías"},
        height=430,
    )
    if mostrar_guard:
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
    st.caption("Mapa: cada círculo es un municipio (ubicado en su cabecera): más grande = más niños; más rojo = mayor necesidad.")

with col_bar:
    barras = df.head(top_n).iloc[::-1].copy()
    barras["tipo"] = ["Prioridad 1" if m == top.municipio else "Otros" for m in barras.municipio]
    fig_bar = px.bar(
        barras, x="indice", y="municipio", orientation="h", text="indice", color="tipo",
        color_discrete_map={"Prioridad 1": "#c0392b", "Otros": "#8a96a8"},
        labels={"indice": "Niños por guardería (+1)", "municipio": "", "tipo": ""}, height=430,
    )
    fig_bar.update_traces(texttemplate="%{text:,.0f}", textposition="outside", cliponaxis=False)
    fig_bar.update_layout(margin=dict(l=0, r=40, t=0, b=0), showlegend=False)
    fig_bar.update_xaxes(range=[0, barras["indice"].max() * 1.35])
    st.plotly_chart(fig_bar, width="stretch")

m1, m2, m3, m4 = st.columns(4)
m1.metric("Prioridad número 1", top.municipio,
          delta=None if top.municipio == "Kanasín" else "antes: Kanasín", delta_color="off")
m2.metric("Niños en la demanda", f"{int(top.demanda):,}")
m3.metric("Guarderías ahí", int(top.oferta),
          delta=f"+{int(top.nuevas)} simuladas" if top.nuevas else None)
m4.metric("Municipios sin guardería", f"{int((df.oferta == 0).sum())} de {len(df)}")

# ----------------------------------------------------------------------------
# Comparador
# ----------------------------------------------------------------------------
st.subheader("Compara municipios")
df["lugar_base"] = df.municipio.map(lugar_base)
df["cambio"] = [
    "=" if a == b else (f"▲ sube {b - a}" if a < b else f"▼ baja {a - b}")
    for a, b in zip(df.lugar, df.lugar_base)
]
default = [m for m in ["Kanasín", "Chemax", "Mérida", "Umán"] if m in df.municipio.values]
sel = st.multiselect("Elige municipios", df.municipio.tolist(), default=default)
cols = {
    "lugar": "Lugar", "lugar_base": "Lugar en el escenario base", "cambio": "Cambio",
    "municipio": "Municipio", "poblacion_total": "Población",
    "ninos_0a2": "Niños 0-2", "ninos_3a5": "Niños 3-5",
    "tasa_participacion_laboral_fem": "Mujeres que trabajan",
    "existentes": "Guarderías existentes", "nuevas": "Nuevas (simuladas)",
    "demanda": "Demanda", "indice": "Índice",
}
cfg = {"Mujeres que trabajan": st.column_config.NumberColumn(format="percent")}
st.dataframe(df[df.municipio.isin(sel)][list(cols)].rename(columns=cols),
             hide_index=True, width="stretch", column_config=cfg)

with st.expander("Ver la tabla completa de los municipios"):
    st.dataframe(df[list(cols)].rename(columns=cols), hide_index=True, width="stretch", column_config=cfg)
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
- *Guarderías*: establecimientos con código SCIAN 624411 (privadas) y 624412 (públicas), más las que se simulen.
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
4. **Los de 3 a 5 años suelen ir a preescolar.** Por eso la app permite contar solo a los bebés de 0 a 2 años.
5. **No se ve el cuidado informal** (abuelas, vecinas, cuidadoras sin registro), muy común en el interior.

**Dato que pediríamos para decidir mejor:** cuántos lugares tiene cada guardería (IMSS, ISSSTE, DIF)
y en qué municipio trabajan las mamás de Kanasín.
"""
    )

st.caption("Integrantes: " + ", ".join(INTEGRANTES) + " · Big Data · Universidad Marista de Mérida")
