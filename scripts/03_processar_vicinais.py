#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script 03: Processar e Classificar Estradas Vicinais
Projeto: Identificação de Estradas Vicinais Municipais - São Paulo

Este script implementa a metodologia de classificação de estradas vicinais:
1. Filtra rodovias OSM segundo critérios definidos
2. Separa área urbana/rural
3. Associa a municípios
4. Gera tabela final de estradas vicinais municipais

Autor: [Nome]
Data: 25/11/2025
"""

import sys
from pathlib import Path
import psycopg2
from psycopg2 import sql
import geopandas as gpd
from sqlalchemy import create_engine
import pandas as pd

# Importar configurações
sys.path.append(str(Path(__file__).parent))
from config import (
    DB_CONFIG, DB_CONNECTION_STRING, TABELAS,
    HIGHWAY_INCLUIR, HIGHWAY_EXCLUIR, SERVICE_EXCLUIR,
    REF_EXCLUIR_PREFIXOS, COMPRIMENTO_MINIMO
)


def conectar_bd():
    """Estabelece conexão com PostgreSQL"""
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        print("✓ Conexão com banco de dados estabelecida")
        return conn
    except psycopg2.Error as e:
        print(f"✗ Erro ao conectar ao banco: {e}")
        sys.exit(1)


def verificar_tabelas(conn):
    """Verifica se as tabelas necessárias existem"""
    cursor = conn.cursor()
    
    tabelas_necessarias = [
        TABELAS['osm_roads'],
        TABELAS['municipios'],
        TABELAS['areas_urbanas']
    ]
    
    print("\nVerificando tabelas necessárias:")
    print("-" * 70)
    
    todas_presentes = True
    for tabela in tabelas_necessarias:
        cursor.execute("""
            SELECT EXISTS (
                SELECT FROM information_schema.tables 
                WHERE table_name = %s
            );
        """, (tabela,))
        
        existe = cursor.fetchone()[0]
        status = "✓" if existe else "✗"
        print(f"{status} {tabela}")
        
        if not existe:
            todas_presentes = False
    
    cursor.close()
    print("-" * 70)
    
    if not todas_presentes:
        print("\n✗ Tabelas necessárias não encontradas!")
        print("Execute: python scripts/02_importar_postgresql.py")
        return False
    
    print("✓ Todas as tabelas estão presentes\n")
    return True


def criar_tabela_vicinais(conn):
    """Cria tabela de estradas vicinais municipais"""
    
    print("Criando tabela de estradas vicinais...")
    print("-" * 70)
    
    cursor = conn.cursor()
    
    # Montar lista de highways para inclusão
    highways_incluir_str = "'" + "','".join(HIGHWAY_INCLUIR) + "'"
    highways_excluir_str = "'" + "','".join(HIGHWAY_EXCLUIR) + "'"
    service_excluir_str = "'" + "','".join(SERVICE_EXCLUIR) + "'"
    ref_pattern = '^(' + '|'.join(REF_EXCLUIR_PREFIXOS) + ')'
    
    # Query SQL principal
    query = f"""
    DROP TABLE IF EXISTS {TABELAS['vicinais']};
    
    CREATE TABLE {TABELAS['vicinais']} AS
    SELECT
        r.osm_id,
        r.name,
        r.ref,
        r.highway,
        r.surface,
        r.tracktype,
        m.cd_mun AS cod_municipio,
        m.nm_mun AS nome_municipio,
        ST_Length(r.way::geography) AS comprimento_m,
        r.way AS geom
    FROM {TABELAS['osm_roads']} r
    JOIN {TABELAS['municipios']} m
      ON ST_Intersects(r.way, m.geom)
    LEFT JOIN {TABELAS['areas_urbanas']} u
      ON ST_Intersects(ST_LineMerge(r.way), u.geom)
    WHERE
        -- 1. Exclusão de rodovias principais
        r.highway NOT IN ({highways_excluir_str})
        AND (r.ref IS NULL OR r.ref !~ '{ref_pattern}')
        
        -- 2. Seleção de vias menores
        AND r.highway IN ({highways_incluir_str})
        
        -- 3. Exclusão de vias internas
        AND (r.service IS NULL OR r.service NOT IN ({service_excluir_str}))
        
        -- 4. Apenas área rural
        AND u.gid IS NULL
        
        -- 5. Comprimento mínimo
        AND ST_Length(r.way::geography) > {COMPRIMENTO_MINIMO};
    
    -- Adicionar coluna de classificação
    ALTER TABLE {TABELAS['vicinais']}
    ADD COLUMN tipo_via_inferido text DEFAULT 'vicinal_municipal_rural';
    
    -- Criar índice espacial
    CREATE INDEX idx_vicinais_geom 
    ON {TABELAS['vicinais']} 
    USING GIST(geom);
    
    -- Criar índice no código do município
    CREATE INDEX idx_vicinais_cod_mun 
    ON {TABELAS['vicinais']}(cod_municipio);
    """
    
    try:
        print("Executando query de classificação...")
        print("(Isso pode levar alguns minutos...)")
        cursor.execute(query)
        conn.commit()
        
        # Contar registros criados
        cursor.execute(f"SELECT COUNT(*) FROM {TABELAS['vicinais']};")
        total = cursor.fetchone()[0]
        
        print(f"✓ Tabela criada com sucesso!")
        print(f"✓ Total de segmentos vicinais identificados: {total:,}")
        
        cursor.close()
        return True
        
    except psycopg2.Error as e:
        print(f"✗ Erro ao criar tabela: {e}")
        conn.rollback()
        cursor.close()
        return False


def calcular_estatisticas_basicas(conn):
    """Calcula estatísticas básicas da malha vicinal"""
    
    print("\nCalculando estatísticas básicas...")
    print("-" * 70)
    
    cursor = conn.cursor()
    
    # Extensão total
    cursor.execute(f"""
        SELECT 
            COUNT(*) as num_segmentos,
            SUM(comprimento_m) / 1000 as extensao_total_km,
            AVG(comprimento_m) as comprimento_medio_m,
            COUNT(DISTINCT cod_municipio) as num_municipios
        FROM {TABELAS['vicinais']};
    """)
    
    stats = cursor.fetchone()
    
    print(f"Número de segmentos: {stats[0]:,}")
    print(f"Extensão total: {stats[1]:,.2f} km")
    print(f"Comprimento médio: {stats[2]:,.2f} m")
    print(f"Municípios com vicinais: {stats[3]}")
    
    # Distribuição por tipo de via
    print("\nDistribuição por tipo de via (highway):")
    cursor.execute(f"""
        SELECT 
            highway,
            COUNT(*) as num_segmentos,
            SUM(comprimento_m) / 1000 as extensao_km,
            ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 2) as percentual
        FROM {TABELAS['vicinais']}
        GROUP BY highway
        ORDER BY num_segmentos DESC;
    """)
    
    for row in cursor.fetchall():
        print(f"  {row[0]:15s}: {row[1]:8,} segmentos | {row[2]:10,.2f} km | {row[3]:6.2f}%")
    
    cursor.close()
    print("-" * 70)


def criar_tabela_estatisticas_municipios(conn):
    """Cria tabela com estatísticas por município"""
    
    print("\nGerando estatísticas por município...")
    
    cursor = conn.cursor()
    
    query = f"""
    DROP TABLE IF EXISTS {TABELAS['estatisticas_mun']};
    
    CREATE TABLE {TABELAS['estatisticas_mun']} AS
    SELECT 
        cod_municipio,
        nome_municipio,
        COUNT(*) as num_segmentos,
        SUM(comprimento_m) / 1000 as extensao_total_km,
        AVG(comprimento_m) as comprimento_medio_m,
        MIN(comprimento_m) as comprimento_min_m,
        MAX(comprimento_m) as comprimento_max_m,
        ST_Union(geom) as geom_vicinais
    FROM {TABELAS['vicinais']}
    GROUP BY cod_municipio, nome_municipio
    ORDER BY extensao_total_km DESC;
    
    -- Adicionar área do município e densidade
    ALTER TABLE {TABELAS['estatisticas_mun']}
    ADD COLUMN area_municipio_km2 numeric,
    ADD COLUMN densidade_km_por_km2 numeric;
    
    UPDATE {TABELAS['estatisticas_mun']} e
    SET area_municipio_km2 = ST_Area(m.geom::geography) / 1000000,
        densidade_km_por_km2 = extensao_total_km / (ST_Area(m.geom::geography) / 1000000)
    FROM {TABELAS['municipios']} m
    WHERE e.cod_municipio = m.cd_mun;
    """
    
    try:
        cursor.execute(query)
        conn.commit()
        print("✓ Tabela de estatísticas municipais criada")
        cursor.close()
        return True
    except psycopg2.Error as e:
        print(f"✗ Erro: {e}")
        conn.rollback()
        cursor.close()
        return False


def exportar_resultados(conn):
    """Exporta resultados para CSV"""
    
    print("\nExportando resultados para CSV...")
    
    engine = create_engine(DB_CONNECTION_STRING)
    
    # Exportar estatísticas municipais
    df_stats = pd.read_sql_query(
        f"SELECT * FROM {TABELAS['estatisticas_mun']} ORDER BY extensao_total_km DESC",
        engine
    )
    
    csv_path = Path(__file__).parent.parent / "resultados" / "estatisticas" / "estatisticas_municipios.csv"
    df_stats.to_csv(csv_path, index=False, encoding='utf-8-sig')
    
    print(f"✓ Exportado: {csv_path}")
    
    # Top 20 municípios
    df_top20 = df_stats.head(20)
    csv_top20 = Path(__file__).parent.parent / "resultados" / "estatisticas" / "top20_municipios.csv"
    df_top20.to_csv(csv_top20, index=False, encoding='utf-8-sig')
    
    print(f"✓ Exportado: {csv_top20}")


def main():
    """Função principal"""
    
    print("="*70)
    print("PROCESSAMENTO E CLASSIFICAÇÃO DE ESTRADAS VICINAIS")
    print("="*70)
    print()
    
    # Conectar ao banco
    conn = conectar_bd()
    
    # Verificar tabelas necessárias
    if not verificar_tabelas(conn):
        conn.close()
        sys.exit(1)
    
    # Criar tabela de vicinais
    if not criar_tabela_vicinais(conn):
        conn.close()
        sys.exit(1)
    
    # Calcular estatísticas básicas
    calcular_estatisticas_basicas(conn)
    
    # Criar tabela de estatísticas por município
    criar_tabela_estatisticas_municipios(conn)
    
    # Exportar resultados
    exportar_resultados(conn)
    
    # Fechar conexão
    conn.close()
    
    print("\n" + "="*70)
    print("✓ PROCESSAMENTO CONCLUÍDO COM SUCESSO!")
    print("="*70)
    print("\nPróximo passo: python scripts/04_validacao.py")
    print("Ou visualizar resultados: python scripts/06_visualizacao.py")


if __name__ == "__main__":
    main()
