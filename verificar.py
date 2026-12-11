"""Corre cada consulta de verificacion.sql y muestra el resultado.
Uso: python verificar.py
"""
import duckdb

sql = open("verificacion.sql", encoding="utf-8").read()
bloques = [b.strip() for b in sql.split(";") if b.strip() and not all(
    l.strip().startswith("--") or not l.strip() for l in b.splitlines())]

con = duckdb.connect()
for b in bloques:
    titulo = next((l for l in b.splitlines() if l.startswith("-- ") and l[3].isdigit()), "")
    print("\n" + "=" * 90 + "\n" + titulo)
    print(con.sql(b).df().to_string(index=False))
