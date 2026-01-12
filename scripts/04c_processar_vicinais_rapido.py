#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script 04c: Processamento RÁPIDO de Vicinais
Versão ultra-otimizada sem buffers, usando apenas LEFT JOIN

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
        print("✓ Conexão estabelecida")
        return conn
    except psycopg2.Error as e:
        print(f"✗ Erro: {e}")
        sys.exit(1)


def processar_rapido(conn):
    print("\n" + "="*70)
    print("PROCESSAMENTO RÁPIDO - SEM BUFFERS")
    print("="*70)
    print("\n📋 ABORDAGEM:")
    print("  • Filtrar vias dentro de SP")
    print("  • Excluir que intersectam DER-SP (sem buffer)")
    print("  • Excluir que intersectam vias residenciais")
    print("  • Usar LEFT JOIN (mais rápido que NOT EXISTS)")
    print()
    
    cursor = conn.cursor()
    
    try:
        print("Processando (pode demorar 1-3 minutos)...")
        
        cursor.execute("DROP TABLE IF EXISTS vicinais_simples;")
        
        # Query otimizada com LEFT JOIN
        cursor.execute("""
            CREATE TABLE vicinais_simples AS
            WITH
            -- Bbox de SP
            sp_extent AS (
                SELECT ST_Envelope(ST_Union(geometry)) as geom
                FROM municipios_sp
            ),
            -- Vias dentro de SP
            vias_sp AS (
                SELECT 
                    r.osm_id,
                    r.name,
                    r.ref,
                    r.highway,
                    r.surface,
                    r.service,
                    r.oneway,
                    r.lanes,
                    r.maxspeed,
                    r.way as geometry
                FROM planet_osm_roads r, sp_extent s
                WHERE 
                    ST_Intersects(r.way, s.geom)
                    AND r.highway IS NOT NULL
                    AND ST_Length(r.way) * 111000 >= 100
            )
            -- Excluir intersecções (LEFT JOIN + IS NULL = não intersecta)
            SELECT 
                v.osm_id,
                v.name as nome_via,
                v.ref,
                v.highway as tipo_osm,
                v.surface as pavimento,
                v.service,
                v.oneway,
                v.lanes,
                v.maxspeed,
                ST_Length(v.geometry) * 111000 as comprimento_m,
                v.geometry,
                m."CD_MUN" as codigo_ibge,
                m."NM_MUN" as municipio,
                'rapido_v1' as metodo
            FROM vias_sp v
            LEFT JOIN malha_rodoviaria_der_sp d
                ON ST_Intersects(v.geometry, d.geometry)
            LEFT JOIN areas_urbanas_sp u
                ON ST_Intersects(v.geometry, u.geometry)
            LEFT JOIN municipios_sp m
                ON ST_Intersects(v.geometry, m.geometry)
            WHERE 
                d.gid IS NULL  -- Não intersecta DER
                AND u.gid IS NULL;  -- Não intersecta urbano
            
            CREATE INDEX idx_vicinais_simples_geom 
            ON vicinais_simples USING GIST(geometry);
        """)
        
        conn.commit()
        
        # Estatísticas
        cursor.execute("SELECT COUNT(*) FROM vicinais_simples;")
        total = cursor.fetchone()[0]
        
        cursor.execute("SELECT SUM(comprimento_m) / 1000 FROM vicinais_simples;")
        total_km = cursor.fetchone()[0] or 0
        
        cursor.execute("""
            SELECT COUNT(DISTINCT codigo_ibge) 
            FROM vicinais_simples 
            WHERE codigo_ibge IS NOT NULL;
        """)
        municipios = cursor.fetchone()[0]
        
        cursor.execute("""
            SELECT tipo_osm, COUNT(*) 
            FROM vicinais_simples
            GROUP BY tipo_osm
            ORDER BY COUNT(*) DESC
            LIMIT 5;
        """)
        tipos = cursor.fetchall()
        
        print("\n" + "="*70)
        print("✓ RESULTADOS")
        print("="*70)
        print(f"  Segmentos vicinais:  {total:>15,}")
        print(f"  Extensão total:      {total_km:>15,.2f} km")
        print(f"  Municípios:          {municipios:>15,} / 645")
        
        print("\n📊 Top 5 tipos de via:")
        for tipo, count in tipos:
            print(f"  {tipo:20s} {count:>10,}")
        
        cursor.close()
        return True
        
    except psycopg2.Error as e:
        print(f"\n✗ Erro: {e}")
        import traceback
        traceback.print_exc()
        conn.rollback()
        cursor.close()
        return False


def exportar(conn):
    print(f"\n" + "="*70)
    print("EXPORTANDO")
    print("="*70)
    
    try:
        OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
        
        engine = create_engine(DB_CONNECTION_STRING)
        
        print("  Lendo dados do banco...")
        gdf = gpd.read_postgis(
            "SELECT * FROM vicinais_simples",
            engine,
            geom_col='geometry'
        )
        
        print(f"  Registros: {len(gdf):,}")
        
        print(f"  Salvando {OUTPUT_GPKG.name}...")
        gdf.to_file(OUTPUT_GPKG, driver='GPKG', layer='vicinais_simples')
        
        size_mb = OUTPUT_GPKG.stat().st_size / (1024*1024)
        
        print(f"\n✓ Exportado!")
        print(f"  Local: {OUTPUT_GPKG}")
        print(f"  Tamanho: {size_mb:.1f} MB")
        
        return True
        
    except Exception as e:
        print(f"\n✗ Erro: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    print("\n" + "="*70)
    print("PROCESSAMENTO RÁPIDO DE VICINAIS")
    print("="*70)
    
    conn = conectar_bd()
    
    if not processar_rapido(conn):
        conn.close()
        sys.exit(1)
    
    if not exportar(conn):
        conn.close()
        sys.exit(1)
    
    conn.close()
    
    print("\n" + "="*70)
    print("✓ CONCLUÍDO!")
    print("="*70)
    print(f"\n📁 {OUTPUT_GPKG}")
    print("\n💡 Para visualizar no VS Code:")
    print("   Clique direito no arquivo → Open Preview")


if __name__ == "__main__":
    main()
