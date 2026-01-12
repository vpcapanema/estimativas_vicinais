#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EXCLUSÃO DER-SP - Buffer nas estaduais/federais
Remove vicinais que coincidem com rodovias DER-SP
"""

import sys
from pathlib import Path
import psycopg2

sys.path.append(str(Path(__file__).parent))
from config import DB_CONFIG, DB_SCHEMA

conn = psycopg2.connect(**DB_CONFIG)
cursor = conn.cursor()

print("="*70)
print("EXCLUSÃO BUFFER DER-SP")
print("="*70)

# 1. Buffer de 50m nas rodovias DER-SP (estaduais e federais)
print("\n1. Criando buffer 50m nas rodovias DER-SP...")
print("   Reprojetando DER para EPSG:4326...")
cursor.execute(f"""
DROP TABLE IF EXISTS {DB_SCHEMA}.buffer_der_sp CASCADE;

CREATE TABLE {DB_SCHEMA}.buffer_der_sp AS
SELECT 
    gid,
    rodovia,
    jurisdicao,
    ST_Buffer(ST_Transform(geometry, 4326)::geography, 50)::geometry as buffer_geom
FROM public.malha_rodoviaria_der_sp
WHERE jurisdicao IN ('Estadual', 'Federal');

CREATE INDEX idx_buffer_der_geom ON {DB_SCHEMA}.buffer_der_sp USING GIST(buffer_geom);
""")
conn.commit()

cursor.execute(f"SELECT COUNT(*) FROM {DB_SCHEMA}.buffer_der_sp;")
total_buffer = cursor.fetchone()[0]
print(f"✓ Buffer criado: {total_buffer:,} rodovias")

# 2. Contar vicinais ANTES da exclusão
cursor.execute(f"SELECT COUNT(*), SUM(comprimento_m)/1000 FROM {DB_SCHEMA}.vicinais_filtradas;")
antes_total, antes_km = cursor.fetchone()
print(f"\n2. Vicinais ANTES da exclusão:")
print(f"   Total: {antes_total:,}")
print(f"   Extensão: {antes_km:,.2f} km")

# 3. Excluir vicinais que intersectam buffer DER-SP
print("\n3. Excluindo vicinais que intersectam DER-SP...")
cursor.execute(f"""
DROP TABLE IF EXISTS {DB_SCHEMA}.vicinais_finais CASCADE;

CREATE TABLE {DB_SCHEMA}.vicinais_finais AS
SELECT 
    v.osm_id,
    v.highway,
    v.name,
    v.ref,
    v.surface,
    v.maxspeed,
    v.lanes,
    v.oneway,
    v.comprimento_m,
    v.geometry
FROM {DB_SCHEMA}.vicinais_filtradas v
LEFT JOIN {DB_SCHEMA}.buffer_der_sp b
    ON ST_Intersects(v.geometry, b.buffer_geom)
WHERE b.gid IS NULL;

CREATE INDEX idx_vicinais_finais_geom ON {DB_SCHEMA}.vicinais_finais USING GIST(geometry);
""")
conn.commit()

# 4. Contar vicinais DEPOIS da exclusão
cursor.execute(f"SELECT COUNT(*), SUM(comprimento_m)/1000 FROM {DB_SCHEMA}.vicinais_finais;")
depois_total, depois_km = cursor.fetchone()

excluidos = antes_total - depois_total
excluidos_km = antes_km - depois_km
pct_excluido = (excluidos / antes_total * 100) if antes_total > 0 else 0

print(f"\n4. Vicinais DEPOIS da exclusão:")
print(f"   Total: {depois_total:,}")
print(f"   Extensão: {depois_km:,.2f} km")

print(f"\n📊 RESUMO DA EXCLUSÃO:")
print(f"   Excluídos: {excluidos:,} segmentos ({pct_excluido:.1f}%)")
print(f"   Excluídos: {excluidos_km:,.2f} km")

cursor.close()
conn.close()

print("\n" + "="*70)
print("✓ VICINAIS FINAIS GERADAS!")
print("="*70)
print(f"\nTabela: {DB_SCHEMA}.vicinais_finais")
print(f"Total: {depois_total:,} vicinais")
print(f"Extensão: {depois_km:,.2f} km")
