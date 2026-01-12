import psycopg2
from config import DB_CONFIG, DB_SCHEMA

conn = psycopg2.connect(**DB_CONFIG)
cur = conn.cursor()

# Tabela original OSM
cur.execute(f"""
    SELECT column_name 
    FROM information_schema.columns 
    WHERE table_schema = '{DB_SCHEMA}' 
    AND table_name = 'planet_osm_roads' 
    ORDER BY ordinal_position
""")

print("Colunas em planet_osm_roads:")
for row in cur.fetchall():
    print(f"  - {row[0]}")

print("\n" + "="*50)

# Tabela vicinais_sp
cur.execute(f"""
    SELECT column_name 
    FROM information_schema.columns 
    WHERE table_schema = '{DB_SCHEMA}' 
    AND table_name = 'vicinais_sp' 
    ORDER BY ordinal_position
""")

print("\nColunas em vicinais_sp:")
for row in cur.fetchall():
    print(f"  - {row[0]}")

cur.close()
conn.close()
