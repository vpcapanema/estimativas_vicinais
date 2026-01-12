#!/usr/bin/env python3
import sys
from pathlib import Path
import psycopg2

sys.path.append(str(Path(__file__).parent))
from config import DB_CONFIG

conn = psycopg2.connect(**DB_CONFIG)
cursor = conn.cursor()

print("Colunas de municipios_sp:")
cursor.execute("""
    SELECT column_name, data_type 
    FROM information_schema.columns 
    WHERE table_name = 'municipios_sp'
    ORDER BY ordinal_position;
""")
for col, dtype in cursor.fetchall():
    print(f"  {col:30s} {dtype}")

cursor.close()
conn.close()
