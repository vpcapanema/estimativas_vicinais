#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script 04d: Processamento SUPER RÁPIDO - Apenas exclui DER-SP
Ignora áreas urbanas para ser rápido

Autor: Sistema
Data: 12/01/2026
"""

import sys
from pathlib import Path
import psycopg2
from sqlalchemy import create_engine
import geopandas as gpd

sys.path.append(str(Path(__file__).parent))
from config import DB_CONFIG, DB_CONNECTION_STRING

OUTPUT_DIR = Path(__file__).parent.parent / "resultados"
OUTPUT_GPKG = OUTPUT_DIR / "vicinais_simples.gpkg"


def conectar_bd():
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        print("✓ Conexão")
        return conn
    except psycopg2.Error as e:
        print(f"✗ Erro: {e}")
        sys.exit(1)


def processar_super_rapido(conn):
    print("\n" + "="*70)
    print("PROCESSAMENTO SUPER RÁPIDO")
    print("="*70)
    print("\n📋 Critério ÚNICO: Excluir sobreposições com DER-SP")
    print("   (Áreas urbanas NÃO são excluídas para ser rápido)")
    print()
    
    cursor = conn.cursor()
    
    try:
        print("Processando (~30-60 segundos)...")
        
        cursor.execute("DROP TABLE IF EXISTS vicinais_simples;")
        
        # Query super simples - só exclui DER-SP
        cursor.execute("""
            CREATE TABLE vicinais_simples AS
            WITH
            sp_extent AS (
                SELECT ST_Envelope(ST_Union(geometry)) as geom
                FROM municipios_sp
            ),
            vias_sp AS (
                SELECT 
                    r.osm_id,
                    r.name,
                    r.ref,
                    r.highway,
                    r.surface,
                    r.way as geometry
                FROM planet_osm_roads r, sp_extent s
                WHERE 
                    ST_Intersects(r.way, s.geom)
                    AND r.highway IS NOT NULL
                    AND ST_Length(r.way) * 111000 >= 100
            )
            SELECT 
                v.osm_id,
                v.name as nome_via,
                v.ref,
                v.highway as tipo_osm,
                v.surface as pavimento,
                ST_Length(v.geometry) * 111000 as comprimento_m,
                v.geometry,
                m."CD_MUN" as codigo_ibge,
                m."NM_MUN" as municipio
            FROM vias_sp v
            LEFT JOIN malha_rodoviaria_der_sp d
                ON ST_Intersects(v.geometry, d.geometry)
            LEFT JOIN municipios_sp m
                ON ST_Intersects(v.geometry, m.geometry)
            WHERE d.gid IS NULL;
            
            CREATE INDEX idx_vicinais_simples_geom 
            ON vicinais_simples USING GIST(geometry);
        """)
        
        conn.commit()
        
        # Stats
        cursor.execute("SELECT COUNT(*), SUM(comprimento_m)/1000, COUNT(DISTINCT codigo_ibge) FROM vicinais_simples;")
        total, km, mun = cursor.fetchone()
        
        print("\n" + "="*70)
        print("✓ RESULTADO")
        print("="*70)
        print(f"  Segmentos:   {total:>12,}")
        print(f"  Extensão:    {km:>12,.1f} km")
        print(f"  Municípios:  {mun:>12,}")
        print("\n⚠️  ATENÇÃO: Inclui vias urbanas (para filtrar, processe manualmente)")
        
        cursor.close()
        return True
        
    except psycopg2.Error as e:
        print(f"\n✗ Erro: {e}")
        conn.rollback()
        return False


def exportar(conn):
    print(f"\nExportando {OUTPUT_GPKG.name}...")
    
    try:
        OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
        engine = create_engine(DB_CONNECTION_STRING)
        
        gdf = gpd.read_postgis("SELECT * FROM vicinais_simples", engine, geom_col='geometry')
        gdf.to_file(OUTPUT_GPKG, driver='GPKG', layer='vicinais_simples')
        
        print(f"✓ Salvo: {OUTPUT_GPKG} ({OUTPUT_GPKG.stat().st_size/(1024*1024):.1f} MB)")
        return True
        
    except Exception as e:
        print(f"✗ Erro: {e}")
        return False


def main():
    print("\n" + "="*70)
    print("VICINAIS - APENAS EXCLUSÃO DER-SP")
    print("="*70)
    
    conn = conectar_bd()
    
    if not processar_super_rapido(conn):
        conn.close()
        sys.exit(1)
    
    if not exportar(conn):
        conn.close()
        sys.exit(1)
    
    conn.close()
    
    print("\n" + "="*70)
    print("✓ PRONTO!")
    print("="*70)
    print(f"\n📁 {OUTPUT_GPKG}")
    print("\n💡 Visualizar: Clique direito → Open Preview")


if __name__ == "__main__":
    main()
