#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
FILTRO RÁPIDO - Gerar Vicinais
1. Filtra vias OSM (exclui urbano)
2. Buffer DER-SP (exclui estaduais/federais)
3. Gera vicinais finais
"""

import sys
from pathlib import Path
import psycopg2
from psycopg2 import sql

sys.path.append(str(Path(__file__).parent))
from config import DB_CONFIG, DB_SCHEMA

conn = psycopg2.connect(**DB_CONFIG)

print("="*70)
print("GERAÇÃO RÁPIDA DE VICINAIS")
print("="*70)

cursor = conn.cursor()

# FILTROS BASEADOS NA ANÁLISE
print("\n📋 CRITÉRIOS:")
print("  INCLUIR: tertiary, unclassified, track")
print("  EXCLUIR: residential (urbano), motorway, primary, secondary, trunk")
print("  EXCLUIR: service driveway, parking_aisle, alley")
print("  EXCLUIR: ref BR-* ou SP-*")
print("  EXCLUIR: nome com 'Rua' ou 'Avenida'")
print("  MÍNIMO: 200m")

print("\n⚙️  Processando...")

cursor.execute(f"""
DROP TABLE IF EXISTS {DB_SCHEMA}.vicinais_filtradas CASCADE;

CREATE TABLE {DB_SCHEMA}.vicinais_filtradas AS
SELECT 
    osm_id,
    highway,
    name,
    ref,
    surface,
    maxspeed,
    lanes,
    oneway,
    ST_Length(way::geography) as comprimento_m,
    way as geometry
FROM {DB_SCHEMA}.planet_osm_roads
WHERE 
    -- INCLUIR tipos menores
    highway IN ('tertiary', 'unclassified', 'track')
    
    -- Excluir rodovias BR/SP
    AND (ref IS NULL OR ref !~ '^(BR|SP)-')
    
    -- Excluir vias com nome urbano
    AND (name IS NULL OR (name NOT ILIKE '%rua %' AND name NOT ILIKE '%avenida %'))
    
    -- Excluir service urbano
    AND (service IS NULL OR service NOT IN ('driveway', 'parking_aisle', 'alley'))
    
    -- Comprimento mínimo
    AND ST_Length(way::geography) >= 200;

CREATE INDEX idx_vicinais_geom ON {DB_SCHEMA}.vicinais_filtradas USING GIST(geometry);
""")

conn.commit()

# Contar resultado
cursor.execute(f"SELECT COUNT(*), SUM(comprimento_m)/1000 FROM {DB_SCHEMA}.vicinais_filtradas;")
total, km = cursor.fetchone()

print(f"\n✓ Vicinais filtradas: {total:,}")
print(f"✓ Extensão total: {km:,.2f} km")

cursor.close()
conn.close()

print("\n" + "="*70)
print("✓ CONCLUÍDO")
print("="*70)
print("\nPróximo: Importar DER-SP e fazer buffer")
