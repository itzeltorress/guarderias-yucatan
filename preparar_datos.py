"""Prepara los datos de la app a partir de los archivos originales del INEGI.
Uso: python preparar_datos.py <denue_inegi_31_.csv> <conjunto_de_datos_iter_31CSV20.csv>
"""
import re, sys
import pandas as pd

DENUE, ITER = sys.argv[1], sys.argv[2]
# Zona Metropolitana de Mérida según el Decreto 165/2026 (Diario Oficial del Estado de Yucatán, 20-feb-2026)
METRO = {"Acanceh", "Conkal", "Chicxulub Pueblo", "Hunucmá", "Kanasín", "Mérida", "Progreso",
         "Samahil", "Timucuy", "Tixkokob", "Tixpéhual", "Ucú", "Umán"}

def dms(s):
    """Convierte 20°38'51.280" N a grados decimales."""
    if not isinstance(s, str):
        return None
    g, m, sec, h = re.match(r"(\d+)°(\d+)'([\d.]+)\" ([NSEW])", s.strip()).groups()
    v = int(g) + int(m) / 60 + float(sec) / 3600
    return -v if h in "SW" else v

# 1) DENUE: solo guarderías (SCIAN 624411 privado, 624412 público), sin datos de contacto
d = pd.read_csv(DENUE, encoding="latin-1", dtype=str)
g = d[d.CODIGO_ACT.isin(["624411", "624412"])].copy()
for c in g.columns:
    g[c] = g[c].str.strip()
g["sector"] = g.CODIGO_ACT.map({"624411": "Privado", "624412": "Público"})
gl = g[["ID", "NOM_ESTAB", "CODIGO_ACT", "sector", "PER_OCU", "CVE_MUN", "MUNICIPIO",
        "LOCALIDAD", "LATITUD", "LONGITUD", "FECHA_ALTA"]].rename(columns=str.lower)
gl.to_csv("data/guarderias_yucatan_denue.csv", index=False, encoding="utf-8")

# 2) ITER: totales municipales (LOC = 0000) y coordenadas de la cabecera (LOC = 0001)
i = pd.read_csv(ITER, dtype=str, encoding="utf-8-sig")
i = i[i.MUN != "000"]
m = i[i.LOC == "0000"][["MUN", "NOM_MUN", "POBTOT", "P_0A2", "P_3A5", "PEA_F", "P_12YMAS_F"]].copy()
cab = i[i.LOC == "0001"][["MUN", "LATITUD", "LONGITUD"]].copy()
cab["lat"] = cab.LATITUD.map(dms)
cab["lon"] = cab.LONGITUD.map(dms)
m = m.merge(cab[["MUN", "lat", "lon"]], on="MUN", how="left")
for c in ["POBTOT", "P_0A2", "P_3A5", "PEA_F", "P_12YMAS_F"]:
    m[c] = m[c].astype(int)

cnt = (g.groupby(["CVE_MUN", "sector"]).size().unstack(fill_value=0)
         .reindex(columns=["Privado", "Público"], fill_value=0))
m = m.merge(cnt, left_on="MUN", right_index=True, how="left").fillna({"Privado": 0, "Público": 0})
m = m.rename(columns={"MUN": "cve_mun", "NOM_MUN": "municipio", "POBTOT": "poblacion_total",
                      "P_0A2": "ninos_0a2", "P_3A5": "ninos_3a5", "PEA_F": "mujeres_pea",
                      "P_12YMAS_F": "mujeres_12ymas", "Privado": "guarderias_privadas",
                      "Público": "guarderias_publicas"})
m[["guarderias_privadas", "guarderias_publicas"]] = m[["guarderias_privadas", "guarderias_publicas"]].astype(int)
m["guarderias_total"] = m.guarderias_privadas + m.guarderias_publicas
m["ninos_0a5"] = m.ninos_0a2 + m.ninos_3a5
m["tasa_participacion_laboral_fem"] = (m.mujeres_pea / m.mujeres_12ymas).round(4)
m["ninos_por_guarderia"] = (m.ninos_0a5 / m.guarderias_total.where(m.guarderias_total > 0)).round(1)
m["ninos_con_mama_trabajando_est"] = (m.ninos_0a5 * m.tasa_participacion_laboral_fem).round(0).astype(int)
m["indice_necesidad"] = (m.ninos_con_mama_trabajando_est / (m.guarderias_total + 1)).round(1)
m["sin_guarderia"] = m.guarderias_total == 0
m["zona_metropolitana_merida"] = m.municipio.isin(METRO)
assert m.zona_metropolitana_merida.sum() == 13, "revisar nombres de la zona metropolitana"
m = m.sort_values("indice_necesidad", ascending=False)
m["ranking"] = range(1, len(m) + 1)
m.to_csv("data/guarderias_municipios_yucatan.csv", index=False, encoding="utf-8")
print(f"{len(m)} municipios, {len(gl)} guarderías")
