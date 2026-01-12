#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Análise Exploratória - Tags OSM
Identifica padrões urbano/rural nas vias
"""

import sys
from pathlib import Path
import psycopg2
import pandas as pd

sys.path.append(str(Path(__file__).parent))
from config import DB_CONFIG, DB_SCHEMA

def conectar():
    return psycopg2.connect(**DB_CONFIG)

print("="*70)
print("ANÁLISE TAGS OSM - IDENTIFICAR URBANO/RURAL")
print("="*70)

conn = conectar()
cursor = conn.cursor()

# 1. Distribuição por highway
print("\n📊 DISTRIBUIÇÃO POR TIPO (highway):\n")
cursor.execute(f"""
    SELECT 
        highway,
        COUNT(*) as total,
        ROUND(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER(), 2) as percentual
    FROM {DB_SCHEMA}.planet_osm_roads
    GROUP BY highway
    ORDER BY total DESC
    LIMIT 20;
""")

for row in cursor.fetchall():
    print(f"{row[0]:20s}: {row[1]:>10,} ({row[2]:>5}%)")

# 2. Service types
print("\n📊 TIPOS DE SERVICE (pode indicar urbano):\n")
cursor.execute(f"""
    SELECT 
        service,
        COUNT(*) as total
    FROM {DB_SCHEMA}.planet_osm_roads
    WHERE service IS NOT NULL
    GROUP BY service
    ORDER BY total DESC;
""")

for row in cursor.fetchall():
    print(f"{row[0]:20s}: {row[1]:>10,}")

# 3. Padrões em nomes
print("\n📊 PADRÕES EM NOMES:\n")
cursor.execute(f"""
    SELECT 
        'Rua' as tipo,
        COUNT(*) as total
    FROM {DB_SCHEMA}.planet_osm_roads
    WHERE name ILIKE '%rua%'
    UNION ALL
    SELECT 'Avenida', COUNT(*)
    FROM {DB_SCHEMA}.planet_osm_roads
    WHERE name ILIKE '%avenida%'
    UNION ALL
    SELECT 'Estrada', COUNT(*)
    FROM {DB_SCHEMA}.planet_osm_roads
    WHERE name ILIKE '%estrada%'
    UNION ALL
    SELECT 'Rodovia', COUNT(*)
    FROM {DB_SCHEMA}.planet_osm_roads
    WHERE name ILIKE '%rodovia%'
    UNION ALL
    SELECT 'Vicinal', COUNT(*)
    FROM {DB_SCHEMA}.planet_osm_roads
    WHERE name ILIKE '%vicinal%';
""")

for row in cursor.fetchall():
    print(f"{row[0]:20s}: {row[1]:>10,}")

# 4. Refs BR/SP
print("\n📊 RODOVIAS BR/SP:\n")
cursor.execute(f"""
    SELECT 
        COUNT(*) FILTER (WHERE ref ~ '^BR-') as br,
        COUNT(*) FILTER (WHERE ref ~ '^SP-') as sp,
        COUNT(*) FILTER (WHERE ref IS NOT NULL) as total_com_ref
    FROM {DB_SCHEMA}.planet_osm_roads;
""")

row = cursor.fetchone()
print(f"BR-*: {row[0]:>10,}")
print(f"SP-*: {row[1]:>10,}")
print(f"Total com ref: {row[2]:>10,}")

# 5. Amostras residential
print("\n📊 AMOSTRAS 'residential' (validar se tem rural):\n")
cursor.execute(f"""
    SELECT name
    FROM {DB_SCHEMA}.planet_osm_roads
    WHERE highway = 'residential' AND name IS NOT NULL
    ORDER BY RANDOM()
    LIMIT 20;
""")

for i, row in enumerate(cursor.fetchall(), 1):
    print(f"{i:2d}. {row[0]}")

cursor.close()
conn.close()

print("\n" + "="*70)
print("✓ ANÁLISE CONCLUÍDA")
print("="*70)
