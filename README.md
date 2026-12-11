# ¿Dónde abrir primero una guardería en Yucatán?

Proyecto final · Big Data · Universidad Marista de Mérida

**Integrantes:** Daniela Novelo, Itzel Torres

## La decisión

- **Pregunta:** ¿En qué municipio de Yucatán conviene abrir primero una estancia infantil?
- **Para quién:** Gobierno del Estado de Yucatán (programa de estancias infantiles).
- **Criterio (equidad / necesidad no atendida):**
  índice = (niños de 0 a 5 años × tasa de participación laboral femenina) ÷ (guarderías existentes + 1)
- **Recomendación:** abrir la primera estancia infantil pública en **Kanasín**: tiene 14,511 niños
  de 0 a 5 años y una sola guardería registrada. En el interior del estado, la siguiente prioridad es
  **Chemax** (5,066 niños y ninguna guardería).

## Archivos

| Archivo | Qué es |
|---|---|
| `app.py` | La app de Streamlit |
| `data/guarderias_municipios_yucatan.csv` | 106 municipios con población, guarderías e índice |
| `data/guarderias_yucatan_denue.csv` | Las 142 guarderías del DENUE, sin datos de contacto |
| `preparar_datos.py` | Script que genera los dos CSV desde los archivos originales del INEGI |
| `verificacion.sql` / `verificar.py` | Consultas DuckDB que comprueban cada cifra de la app y la presentación |
| `requirements.txt` | Librerías que instala Streamlit Cloud |

## Fuentes

- INEGI, **DENUE**, descarga de Yucatán (altas hasta abril de 2026), códigos SCIAN 624411 (guarderías
  privadas) y 624412 (guarderías públicas). https://www.inegi.org.mx/app/descarga/?ti=6
- INEGI, **Censo de Población y Vivienda 2020, ITER** (principales resultados por localidad), Yucatán.
  https://www.inegi.org.mx/app/scitel/Default?ev=9
- **Zona Metropolitana de Mérida:** Decreto 165/2026, Diario Oficial del Estado de Yucatán, 20 de febrero
  de 2026 (13 municipios).

Se eliminaron teléfonos, correos, páginas web, razones sociales y direcciones de los establecimientos.

## Cómo publicar la app (Streamlit Community Cloud)

1. Creen una cuenta en https://github.com y un repositorio **público** nuevo (por ejemplo `guarderias-yucatan`).
2. Suban todos los archivos de esta carpeta, respetando la carpeta `data/`
   (en GitHub: *Add file → Upload files*, arrastren todo y den *Commit changes*).
3. Editen `app.py` (línea `INTEGRANTES = [...]`) y este README con sus nombres.
4. Entren a https://share.streamlit.io con su cuenta de GitHub → **Create app** →
   elijan el repositorio, rama `main` y archivo `app.py` → **Deploy**.
5. En 2-3 minutos tendrán un link tipo `https://guarderias-yucatan.streamlit.app`. Ese link va en Canvas.

## Correr en su computadora (opcional)

```bash
pip install -r requirements.txt
streamlit run app.py
python verificar.py      # muestra las consultas de verificación
```

Para regenerar los datos desde los archivos del INEGI:

```bash
python preparar_datos.py denue_inegi_31_.csv conjunto_de_datos_iter_31CSV20.csv
```
