#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script 04b: Processamento Otimizado de Vicinais - Por Exclusão Espacial
Versão otimizada que processa apenas SP e usa queries mais eficientes

Autor: Sistema
Data: 12/01/2026
"""

import sys
from pathlib import Path
import psycopg2
from sqlalchemy import create_engine
import geopandas as gpd
import time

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


def processar_vicinais_otimizado(conn):
    print("\n" + "="*70)
    print("PROCESSAMENTO OTIMIZADO - APENAS ESTADO DE SÃO PAULO")
    print("="*70)
    print("\n📋 ESTRATÉGIA:")
    print("  1. Criar envelope (bbox) do estado de SP")
    print("  2. Filtrar vias OSM dentro do bbox (muito mais rápido)")
    print("  3. Excluir sobreposições com DER-SP")
    print("  4. Excluir sobreposições com vias residenciais (áreas urbanas)")
    print("  5. Exportar resultado")
    print()
    
    cursor = conn.cursor()
    
    try:
        # Passo 1: Criar bbox de SP
        print("Passo 1/5: Criando envelope do estado de SP...")
        cursor.execute("DROP TABLE IF EXISTS sp_bbox;")
        cursor.execute("""
            CREATE TABLE sp_bbox AS
            SELECT ST_Envelope(ST_Union(geometry)) as geometry
            FROM municipios_sp;
            
            CREATE INDEX idx_sp_bbox_geom ON sp_bbox USING GIST(geometry);
        """)
        conn.commit()
        print("  ✓ Envelope criado")
        
        # Passo 2: Filtrar vias OSM dentro de SP
        print("\nPasso 2/5: Filtrando vias dentro de SP (pode demorar ~30s)...")
        start = time.time()
        
        cursor.execute("DROP TABLE IF EXISTS vias_sp_temp;")
        cursor.execute("""
            CREATE TABLE vias_sp_temp AS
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
            FROM planet_osm_roads r, sp_bbox b
            WHERE 
                ST_Intersects(r.way, b.geometry)
                AND r.highway IS NOT NULL
                AND ST_Length(r.way) * 111000 >= 100;
            
            CREATE INDEX idx_vias_sp_temp_geom 
            ON vias_sp_temp USING GIST(geometry);
        """)
        conn.commit()
        
        cursor.execute("SELECT COUNT(*) FROM vias_sp_temp;")
        count_sp = cursor.fetchone()[0]
        elapsed = time.time() - start
        print(f"  ✓ Vias em SP: {count_sp:,} ({elapsed:.1f}s)")
        
        # Passo 3: Verificar/Criar buffer DER-SP
        print("\nPasso 3/5: Preparando buffer DER-SP...")
        cursor.execute("""
            SELECT EXISTS (
                SELECT FROM information_schema.tables 
                WHERE table_name = 'buffer_der_temp'
            );
        """)
        
        if not cursor.fetchone()[0]:
            print("  Criando buffer (primeira vez, pode demorar ~1min)...")
            start = time.time()
            cursor.execute("""
                CREATE TABLE buffer_der_temp AS
                SELECT 
                    gid,
                    ST_Buffer(geometry, 0.0005) as geometry
                FROM malha_rodoviaria_der_sp;
                
                CREATE INDEX idx_buffer_der_temp_geom 
                ON buffer_der_temp USING GIST(geometry);
            """)
            conn.commit()
            elapsed = time.time() - start
            print(f"  ✓ Buffer DER criado ({elapsed:.1f}s)")
        else:
            print("  ✓ Buffer DER já existe (reusando)")
        
        # Passo 4: Processar exclusões
        print("\nPasso 4/5: Aplicando filtros de exclusão (pode demorar ~1-2min)...")
        start = time.time()
        
        cursor.execute("DROP TABLE IF EXISTS vicinais_simples;")
        cursor.execute("""
            CREATE TABLE vicinais_simples AS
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
                'otimizado_v1' as metodo
            FROM vias_sp_temp v
            LEFT JOIN municipios_sp m
                ON ST_Intersects(v.geometry, m.geometry)
            WHERE 
                -- Não intersecta com buffer DER-SP
                NOT EXISTS (
                    SELECT 1 FROM buffer_der_temp b 
                    WHERE ST_Intersects(v.geometry, b.geometry)
                )
                -- Não intersecta com vias residenciais (áreas urbanas)
                AND NOT EXISTS (
                    SELECT 1 FROM areas_urbanas_sp u 
                    WHERE ST_Intersects(v.geometry, u.geometry)
                );
            
            CREATE INDEX idx_vicinais_simples_geom 
            ON vicinais_simples USING GIST(geometry);
            
            CREATE INDEX idx_vicinais_simples_tipo 
            ON vicinais_simples(tipo_osm);
        """)
        conn.commit()
        
        elapsed = time.time() - start
        print(f"  ✓ Filtros aplicados ({elapsed:.1f}s)")
        
        # Estatísticas
        print("\nPasso 5/5: Calculando estatísticas...")
        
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
            SELECT tipo_osm, COUNT(*), 
                   ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1) as pct
            FROM vicinais_simples
            GROUP BY tipo_osm
            ORDER BY COUNT(*) DESC
            LIMIT 10;
        """)
        dist = cursor.fetchall()
        
        print("\n" + "="*70)
        print("✓ RESULTADOS")
        print("="*70)
        print(f"  Segmentos vicinais:  {total:>15,}")
        print(f"  Extensão total:      {total_km:>15,.2f} km")
        print(f"  Municípios cobertos: {municipios:>15,} / 645")
        print(f"  Cobertura:           {(municipios/645)*100:>15,.1f}%")
        
        print("\n📊 Distribuição por tipo OSM (top 10):")
        print("-"*70)
        for tipo, count, pct in dist:
            tipo_str = tipo if tipo else '(sem tag)'
            print(f"  {tipo_str:20s} {count:>10,} ({pct:>5.1f}%)")
        
        # Limpar temporárias (mantém buffer_der_temp para reutilizar)
        cursor.execute("""
            DROP TABLE IF EXISTS sp_bbox;
            DROP TABLE IF EXISTS vias_sp_temp;
        """)
        conn.commit()
        print("\n💡 Dica: buffer_der_temp foi mantido para próximas execuções")
        
        cursor.close()
        return True
        
    except psycopg2.Error as e:
        print(f"\n✗ Erro: {e}")
        conn.rollback()
        cursor.close()
        return False


def exportar_geopackage(conn):
    print(f"\n" + "="*70)
    print("EXPORTANDO GEOPACKAGE")
    print("="*70)
    print(f"\n  Arquivo: {OUTPUT_GPKG.name}")
    
    try:
        OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
        
        engine = create_engine(DB_CONNECTION_STRING)
        
        print("  Lendo dados...")
        gdf = gpd.read_postgis(
            "SELECT * FROM vicinais_simples",
            engine,
            geom_col='geometry'
        )
        
        print(f"  Registros: {len(gdf):,}")
        
        print("  Salvando...")
        gdf.to_file(OUTPUT_GPKG, driver='GPKG', layer='vicinais_simples')
        
        size_mb = OUTPUT_GPKG.stat().st_size / (1024*1024)
        
        print(f"\n✓ Arquivo criado!")
        print(f"  Local: {OUTPUT_GPKG}")
        print(f"  Tamanho: {size_mb:.1f} MB")
        
        return True
        
    except Exception as e:
        print(f"\n✗ Erro ao exportar: {e}")
        return False


def main():
    print("\n" + "="*70)
    print("PROCESSAMENTO OTIMIZADO DE VICINAIS")
    print("Método: Exclusão Espacial (DER-SP + Áreas Urbanas)")
    print("="*70)
    
    conn = conectar_bd()
    
    if not processar_vicinais_otimizado(conn):
        conn.close()
        sys.exit(1)
    
    if not exportar_geopackage(conn):
        conn.close()
        sys.exit(1)
    
    conn.close()
    
    print("\n" + "="*70)
    print("✓ PROCESSAMENTO CONCLUÍDO!")
    print("="*70)
    print(f"\n📁 Arquivo: {OUTPUT_GPKG}")
    print("\n💡 Para visualizar:")
    print("   - Clique direito no arquivo → Open Preview")
    print("   - Ou: code '" + str(OUTPUT_GPKG) + "'")


if __name__ == "__main__":
    main()
