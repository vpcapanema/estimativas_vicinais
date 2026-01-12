#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
RECORTAR VICINAIS PARA ESTADO DE SÃO PAULO
"""

import sys
from pathlib import Path
import geopandas as gpd
from sqlalchemy import create_engine
import psycopg2

sys.path.append(str(Path(__file__).parent))
from config import DB_CONNECTION_STRING, DB_SCHEMA, DB_CONFIG

print("="*70)
print("RECORTANDO VICINAIS PARA SÃO PAULO")
print("="*70)

engine = create_engine(DB_CONNECTION_STRING)
conn = psycopg2.connect(**DB_CONFIG)
cur = conn.cursor()

# 1. Verificar se municípios SP já foram importados
print("\n1. Verificando municípios de São Paulo...")
cur.execute(f"""
    SELECT COUNT(*) 
    FROM information_schema.tables 
    WHERE table_schema = '{DB_SCHEMA}' 
    AND table_name = 'municipios_sp'
""")

if cur.fetchone()[0] == 0:
    print("   Importando municípios de São Paulo...")
    
    # Buscar arquivo de municípios
    dados_dir = Path(__file__).parent.parent / "dados" / "ibge"
    shp_file = dados_dir / "SP_Municipios_2022.shp"
    
    if shp_file.exists():
        print(f"   Arquivo: {shp_file.name}")
        gdf_mun = gpd.read_file(shp_file)
        
        # Filtrar apenas São Paulo (código IBGE UF = 35)
        if 'CD_UF' in gdf_mun.columns:
            gdf_mun = gdf_mun[gdf_mun['CD_UF'] == '35']
        elif 'SIGLA_UF' in gdf_mun.columns:
            gdf_mun = gdf_mun[gdf_mun['SIGLA_UF'] == 'SP']
        
        # Reprojetar para EPSG:4326 se necessário
        if gdf_mun.crs != 'EPSG:4326':
            gdf_mun = gdf_mun.to_crs('EPSG:4326')
        
        gdf_mun.to_postgis(
            'municipios_sp',
            engine,
            schema=DB_SCHEMA,
            if_exists='replace',
            index=False
        )
        print(f"✓ {len(gdf_mun)} municípios importados")
    else:
        print("   ⚠ Arquivo de municípios não encontrado!")
        print("   Usando dissolve de todos os municípios como alternativa...")
else:
    cur.execute(f"SELECT COUNT(*) FROM {DB_SCHEMA}.municipios_sp")
    n_mun = cur.fetchone()[0]
    print(f"✓ {n_mun} municípios já importados")

# 2. Criar polígono do estado de SP (dissolve dos municípios)
print("\n2. Criando polígono do Estado de São Paulo...")
cur.execute(f"""
    DROP TABLE IF EXISTS {DB_SCHEMA}.estado_sp;
    
    CREATE TABLE {DB_SCHEMA}.estado_sp AS
    SELECT 
        'SP' as uf,
        ST_Union(geometry) as geometry
    FROM {DB_SCHEMA}.municipios_sp;
    
    CREATE INDEX idx_estado_sp_geom ON {DB_SCHEMA}.estado_sp USING GIST(geometry);
""")
conn.commit()
print("✓ Polígono criado")

# 3. Contar vicinais ANTES do recorte
print("\n3. Vicinais ANTES do recorte:")
cur.execute(f"""
    SELECT 
        COUNT(*) as total,
        ROUND(SUM(comprimento_m)::numeric/1000, 2) as km_total
    FROM {DB_SCHEMA}.vicinais_finais
""")
antes = cur.fetchone()
print(f"   Total: {antes[0]:,}")
print(f"   Extensão: {antes[1]:,} km")

# 4. Recortar vicinais para SP
print("\n4. Recortando vicinais para São Paulo...")
cur.execute(f"""
    DROP TABLE IF EXISTS {DB_SCHEMA}.vicinais_sp;
    
    CREATE TABLE {DB_SCHEMA}.vicinais_sp AS
    SELECT 
        v.osm_id,
        v.highway,
        v.name,
        v.ref,
        v.surface,
        v.maxspeed,
        v.lanes,
        v.oneway,
        ST_Intersection(v.geometry, sp.geometry) as geometry,
        ST_Length(ST_Intersection(v.geometry, sp.geometry)::geography) as comprimento_m
    FROM {DB_SCHEMA}.vicinais_finais v
    INNER JOIN {DB_SCHEMA}.estado_sp sp
        ON ST_Intersects(v.geometry, sp.geometry);
    
    CREATE INDEX idx_vicinais_sp_geom ON {DB_SCHEMA}.vicinais_sp USING GIST(geometry);
    CREATE INDEX idx_vicinais_sp_highway ON {DB_SCHEMA}.vicinais_sp(highway);
""")
conn.commit()

# 5. Contar vicinais DEPOIS do recorte
print("\n5. Vicinais DEPOIS do recorte:")
cur.execute(f"""
    SELECT 
        COUNT(*) as total,
        ROUND(SUM(comprimento_m)::numeric/1000, 2) as km_total
    FROM {DB_SCHEMA}.vicinais_sp
""")
depois = cur.fetchone()
print(f"   Total: {depois[0]:,}")
print(f"   Extensão: {depois[1]:,} km")

# 6. Resumo
print("\n" + "="*70)
print("📊 RESUMO DO RECORTE:")
print("="*70)
excluidos = antes[0] - depois[0]
km_excluidos = float(antes[1]) - float(depois[1])
print(f"Excluídos: {excluidos:,} segmentos ({excluidos/antes[0]*100:.1f}%)")
print(f"Excluídos: {km_excluidos:,.2f} km ({km_excluidos/float(antes[1])*100:.1f}%)")

print("\n" + "="*70)
print("✓ VICINAIS RECORTADAS PARA SÃO PAULO!")
print("="*70)
print(f"\nTabela: {DB_SCHEMA}.vicinais_sp")
print(f"Total: {depois[0]:,} vicinais")
print(f"Extensão: {depois[1]:,} km")

cur.close()
conn.close()
engine.dispose()
