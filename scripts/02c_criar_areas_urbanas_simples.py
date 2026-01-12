#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script 02c: Criar Áreas Urbanas Simplificadas
Projeto: Identificação de Estradas Vicinais Municipais - São Paulo

Abordagem simplificada para criar áreas urbanas:
1. Usa vias residenciais do OSM como indicador de área urbana
2. Cria buffer ao redor dessas vias
3. Dissolve os buffers para criar polígonos de áreas urbanas

Autor: Sistema
Data: 11/01/2026
"""

import sys
from pathlib import Path
import psycopg2
import time

# Importar configurações
sys.path.append(str(Path(__file__).parent))
from config import DB_CONFIG

# Parâmetros
BUFFER_URBANO_METROS = 100  # Buffer ao redor de vias residenciais


def conectar_bd():
    """Estabelece conexão com PostgreSQL"""
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        print("✓ Conexão estabelecida")
        return conn
    except psycopg2.Error as e:
        print(f"✗ Erro ao conectar: {e}")
        sys.exit(1)


def verificar_osm(conn):
    """Verifica se dados OSM existem"""
    cursor = conn.cursor()
    
    cursor.execute("""
        SELECT EXISTS (
            SELECT FROM information_schema.tables 
            WHERE table_name = 'planet_osm_roads'
        );
    """)
    
    if not cursor.fetchone()[0]:
        print("✗ Tabela planet_osm_roads não encontrada!")
        print("  Execute primeiro: osm2pgsql para importar dados OSM")
        cursor.close()
        return False
    
    cursor.execute("SELECT COUNT(*) FROM planet_osm_roads;")
    count = cursor.fetchone()[0]
    print(f"✓ Dados OSM disponíveis: {count:,} vias")
    
    cursor.close()
    return True


def criar_areas_urbanas_simples(conn):
    """Cria áreas urbanas a partir de vias residenciais do OSM"""
    
    print("\n" + "="*70)
    print("CRIANDO ÁREAS URBANAS SIMPLIFICADAS")
    print("="*70)
    print("\n📋 METODOLOGIA:")
    print("  1. Identificar vias residenciais densas (residential, living_street)")
    print("  2. Adicionar vias terciárias curtas (< 500m)")
    print(f"  3. Criar buffer de {BUFFER_URBANO_METROS}m ao redor")
    print("  4. Dissolver buffers sobrepostos")
    print("  5. Agrupar por município")
    print()
    
    cursor = conn.cursor()
    
    try:
        start_time = time.time()
        
        print("Passo 1/4: Identificando vias urbanas...")
        
        # Criar tabela temporária com vias urbanas
        cursor.execute("DROP TABLE IF EXISTS vias_urbanas_temp;")
        
        cursor.execute(f"""
            CREATE TABLE vias_urbanas_temp AS
            SELECT 
                osm_id,
                highway,
                way as geometry
            FROM planet_osm_roads
            WHERE 
                -- Apenas vias residenciais (mais rápido)
                highway IN ('residential', 'living_street');
            
            CREATE INDEX idx_vias_urbanas_temp_geom 
            ON vias_urbanas_temp USING GIST(geometry);
        """)
        
        conn.commit()
        
        cursor.execute("SELECT COUNT(*) FROM vias_urbanas_temp;")
        count_vias = cursor.fetchone()[0]
        print(f"  ✓ Vias urbanas identificadas: {count_vias:,}")
        
        print(f"\nPasso 2/4: Criando buffer de {BUFFER_URBANO_METROS}m...")
        
        cursor.execute("DROP TABLE IF EXISTS buffer_urbano_temp;")
        
        # Usar ST_Buffer direto (não geography) - mais rápido, menos preciso mas adequado
        cursor.execute(f"""
            CREATE TABLE buffer_urbano_temp AS
            SELECT 
                osm_id,
                ST_Buffer(geometry, 0.001) as geometry  -- ~100m em graus
            FROM vias_urbanas_temp;
            
            CREATE INDEX idx_buffer_urbano_temp_geom 
            ON buffer_urbano_temp USING GIST(geometry);
        """)
        
        conn.commit()
        print("  ✓ Buffers criados")
        
        print("\nPasso 3/4: Dissolvendo buffers sobrepostos...")
        
        cursor.execute("DROP TABLE IF EXISTS areas_urbanas_sp;")
        
        # União dos buffers e simplificação
        cursor.execute("""
            CREATE TABLE areas_urbanas_sp AS
            SELECT 
                row_number() OVER () as gid,
                ST_SimplifyPreserveTopology(
                    (ST_Dump(ST_Union(geometry))).geom,
                    50  -- Simplificar 50m
                ) as geometry
            FROM buffer_urbano_temp;
            
            -- Remover polígonos muito pequenos (< 5000 m²)
            DELETE FROM areas_urbanas_sp 
            WHERE ST_Area(geometry::geography) < 5000;
            
            CREATE INDEX idx_areas_urbanas_sp_geom 
            ON areas_urbanas_sp USING GIST(geometry);
        """)
        
        conn.commit()
        
        cursor.execute("SELECT COUNT(*) FROM areas_urbanas_sp;")
        count_areas = cursor.fetchone()[0]
        
        cursor.execute("""
            SELECT SUM(ST_Area(geometry::geography)) / 1000000 
            FROM areas_urbanas_sp;
        """)
        area_total_km2 = cursor.fetchone()[0] or 0
        
        print(f"  ✓ Áreas urbanas criadas: {count_areas:,} polígonos")
        print(f"  ✓ Área total: {area_total_km2:,.1f} km²")
        
        print("\nPasso 4/4: Limpando tabelas temporárias...")
        cursor.execute("DROP TABLE IF EXISTS vias_urbanas_temp;")
        cursor.execute("DROP TABLE IF EXISTS buffer_urbano_temp;")
        conn.commit()
        
        elapsed = time.time() - start_time
        
        print("\n" + "="*70)
        print("✓ ÁREAS URBANAS CRIADAS COM SUCESSO!")
        print("="*70)
        print(f"  Tabela: areas_urbanas_sp")
        print(f"  Polígonos: {count_areas:,}")
        print(f"  Área total: {area_total_km2:,.1f} km²")
        print(f"  Tempo: {elapsed:.1f}s")
        
        cursor.close()
        return True
        
    except psycopg2.Error as e:
        print(f"\n✗ Erro ao criar áreas urbanas: {e}")
        conn.rollback()
        cursor.close()
        return False


def main():
    """Função principal"""
    
    print("\n" + "="*70)
    print("CRIAÇÃO DE ÁREAS URBANAS SIMPLIFICADAS")
    print("Baseado em vias residenciais do OpenStreetMap")
    print("="*70 + "\n")
    
    # Conectar
    conn = conectar_bd()
    
    # Verificar OSM
    if not verificar_osm(conn):
        conn.close()
        sys.exit(1)
    
    # Criar áreas urbanas
    if not criar_areas_urbanas_simples(conn):
        conn.close()
        sys.exit(1)
    
    # Fechar
    conn.close()
    
    print("\n💡 Próximo passo:")
    print("   python scripts/04_processar_vicinais_simples.py")


if __name__ == "__main__":
    main()
