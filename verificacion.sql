-- Consultas para verificar cada cifra de la app y de la presentación.
-- Se corren con DuckDB desde la carpeta del proyecto:
--   python verificar.py        (o en la terminal: duckdb < verificacion.sql)

-- 1. Total de guarderías en Yucatán, por sector  (esperado: 94 privadas + 48 públicas = 142)
SELECT sector, COUNT(*) AS guarderias
FROM 'data/guarderias_yucatan_denue.csv'
GROUP BY sector
UNION ALL
SELECT 'TOTAL', COUNT(*) FROM 'data/guarderias_yucatan_denue.csv';

-- 2. Kanasín: niños de 0 a 5 años y guarderías  (esperado: 14,511 niños y 1 guardería)
SELECT municipio, poblacion_total, ninos_0a2, ninos_3a5, ninos_0a5,
       guarderias_publicas, guarderias_privadas, guarderias_total
FROM 'data/guarderias_municipios_yucatan.csv'
WHERE municipio = 'Kanasín';

-- 3. La guardería de Kanasín, contada directamente en el DENUE
SELECT nom_estab, sector, per_ocu, fecha_alta
FROM 'data/guarderias_yucatan_denue.csv'
WHERE municipio = 'Kanasín';

-- 4. Municipios sin ninguna guardería y cuántos niños viven en ellos  (esperado: 73 municipios, 54,112 niños)
SELECT COUNT(*) AS municipios_sin_guarderia, SUM(ninos_0a5) AS ninos_0a5
FROM 'data/guarderias_municipios_yucatan.csv'
WHERE guarderias_total = 0;

-- 5. Concentración en Mérida  (esperado: 86 de 142 = 61 %)
SELECT SUM(guarderias_total) FILTER (WHERE municipio = 'Mérida') AS guarderias_merida,
       SUM(guarderias_total) AS guarderias_estado,
       ROUND(100.0 * SUM(guarderias_total) FILTER (WHERE municipio = 'Mérida') / SUM(guarderias_total), 1) AS pct
FROM 'data/guarderias_municipios_yucatan.csv';

-- 6. Ranking del índice de necesidad, recalculado desde cero (los 10 primeros)
SELECT municipio, ninos_0a5, ROUND(tasa_participacion_laboral_fem, 4) AS tasa_fem, guarderias_total,
       ROUND(ninos_0a5 * mujeres_pea / mujeres_12ymas) AS ninos_mama_trabaja,
       ROUND(ROUND(ninos_0a5 * mujeres_pea / mujeres_12ymas) / (guarderias_total + 1), 1) AS indice
FROM 'data/guarderias_municipios_yucatan.csv'
ORDER BY indice DESC
LIMIT 10;

-- 7. Prioridad fuera de la zona metropolitana de Mérida  (esperado: Chemax, 5,066 niños, 0 guarderías)
SELECT municipio, ninos_0a5, guarderias_total, indice_necesidad
FROM 'data/guarderias_municipios_yucatan.csv'
WHERE NOT zona_metropolitana_merida
ORDER BY indice_necesidad DESC
LIMIT 5;

-- 8. Mérida, la alternativa descartada  (esperado: 76,299 niños, 86 guarderías, ~887 niños por guardería, lugar 21)
SELECT municipio, ninos_0a5, guarderias_total, ninos_por_guarderia, ranking
FROM 'data/guarderias_municipios_yucatan.csv'
WHERE municipio IN ('Mérida', 'Umán', 'Chemax');
