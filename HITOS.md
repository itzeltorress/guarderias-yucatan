# Textos para entregar los hitos

## Hito 1. Pregunta y datos

**Integrantes:** Daniela Novelo, Itzel Torres

**Pregunta de decisión:** ¿En qué municipio de Yucatán debe abrir primero una estancia infantil pública el Gobierno del Estado?

**Para quién:** Gobierno del Estado de Yucatán (programa de estancias infantiles).

**Criterio:** equidad, es decir, atender primero la mayor necesidad no atendida.
Índice = (niños de 0 a 5 años × tasa de participación laboral femenina) ÷ (guarderías existentes + 1).

**Bases de datos:**
1. INEGI, Directorio Estadístico Nacional de Unidades Económicas (DENUE), Yucatán. Se usan los códigos SCIAN 624411 (guarderías privadas) y 624412 (guarderías públicas), con altas hasta abril de 2026. https://www.inegi.org.mx/app/descarga/?ti=6
2. INEGI, Censo de Población y Vivienda 2020, Principales resultados por localidad (ITER), Yucatán. https://www.inegi.org.mx/app/scitel/Default?ev=9

Los dos son datos abiertos. Antes de usarlos se eliminaron teléfonos, correos, páginas web, razones sociales y direcciones.

## Hito 2. Avance

Link de la app publicada: https://[nombre].streamlit.app

## Hito 3. Entrega final

Link final de la app en Canvas: https://[nombre].streamlit.app

Presentación en clase de 7 minutos con la app en vivo. El guion por tiempos está en las notas del orador de la presentación.

## Preguntas que les pueden hacer (y cómo responder)

- **¿Por qué suman 1 a las guarderías?** Porque 73 municipios tienen 0 guarderías y no se puede dividir entre cero. Sumar 1 permite compararlos sin cambiar el orden de los municipios grandes.
- **¿Por qué ajustan por mujeres que trabajan?** Porque la guardería la necesita sobre todo la familia en la que la mamá trabaja. Aun sin el ajuste, Kanasín queda en primer lugar.
- **¿Y si las mamás de Kanasín usan guarderías en Mérida?** Es nuestra limitación principal. Si fuera así, la prioridad pasaría a Chemax, que es lo que muestra la app al excluir la zona metropolitana.
- **¿Cómo comprueban sus cifras?** Corriendo `python verificar.py`, que ejecuta las consultas de `verificacion.sql` sobre los CSV de la app.
- **¿Por qué los niños son de 2020?** Es el último censo con datos por municipio. Las proyecciones de CONAPO servirían para actualizar la cifra.
