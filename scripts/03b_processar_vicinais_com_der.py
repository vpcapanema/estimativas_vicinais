#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script: Processar Estradas Vicinais com Validação DER-SP
Projeto: Identificação de Estradas Vicinais Municipais - São Paulo

Este script processa os dados OSM para identificar estradas vicinais municipais,
utilizando a malha rodoviária oficial do DER-SP como referência para:
1. Excluir rodovias estaduais com maior precisão
2. Validar a classificação das vicinais
3. Comparar completude do OSM

Melhorias em relação ao script 03:
- Usa dados oficiais DER-SP para identificar rodovias estaduais
- Buffer de exclusão ao redor de SPs (ex: 50m)
- Validação cruzada OSM vs DER-SP
- Métricas de qualidade da identificação

Autor: [Nome]
Data: 25/11/2025
"""

import sys
from pathlib import Path
import psycopg2
from sqlalchemy import create_engine
import pandas as pd
import geopandas as gpd

# Importar configurações
sys.path.append(str(Path(__file__).parent))
from config import (
    DB_CONFIG, DB_CONNECTION_STRING,
    HIGHWAY_INCLUIR, HIGHWAY_EXCLUIR, 
    SERVICE_EXCLUIR, COMPRIMENTO_MINIMO,
    TABELAS, EPSG_TARGET
)

# Distância de buffer para exclusão de rodovias estaduais (metros)
BUFFER_EXCLUSAO_SP = 50


def conectar_bd():
    """Estabelece conexão com PostgreSQL"""
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        print("✓ Conexão com banco de dados estabelecida")
        return conn
    except psycopg2.Error as e:
        print(f"✗ Erro ao conectar ao banco: {e}")
        sys.exit(1)


def verificar_tabelas_necessarias(conn):
    """Verifica se todas as tabelas necessárias existem"""
    
    print("\nVerificando tabelas necessárias...")
    print("-" * 70)
    
    cursor = conn.cursor()
    
    tabelas_requeridas = {
        'planet_osm_roads': 'Dados OSM',
        'municipios_sp': 'Municípios SP',
        'areas_urbanas_sp': 'Áreas urbanas',
        'malha_rodoviaria_der_sp': 'Malha DER-SP'
    }
    
    todas_ok = True
    
    for tabela, descricao in tabelas_requeridas.items():
        cursor.execute(f"""
            SELECT EXISTS (
                SELECT FROM information_schema.tables 
                WHERE table_name = '{tabela}'
            );
        """)
        
        existe = cursor.fetchone()[0]
        
        if existe:
            # Contar registros
            cursor.execute(f"SELECT COUNT(*) FROM {tabela};")
            count = cursor.fetchone()[0]
            print(f"  ✓ {descricao:30s} | {count:>10,} registros")
        else:
            print(f"  ✗ {descricao:30s} | Não encontrada")
            todas_ok = False
    
    cursor.close()
    
    if not todas_ok:
        print("\n⚠ Algumas tabelas estão faltando!")
        print("\nExecute os scripts de importação:")
        print("  1. python scripts/02_importar_postgresql.py")
        print("  2. python scripts/02b_importar_malha_der.py")
        sys.exit(1)
    
    print("\n✓ Todas as tabelas necessárias estão disponíveis")


def criar_buffer_exclusao_der(conn):
    """Cria buffer ao redor das rodovias DER-SP para exclusão"""
    
    print("\nCriando buffer de exclusão ao redor de rodovias estaduais...")
    print("-" * 70)
    
    cursor = conn.cursor()
    
    try:
        # Dropar tabela se existir
        cursor.execute("DROP TABLE IF EXISTS buffer_exclusao_der_sp;")
        
        # Criar buffer apenas para rodovias estaduais (SPs)
        print(f"  Buffer: {BUFFER_EXCLUSAO_SP}m")
        
        cursor.execute(f"""
            CREATE TABLE buffer_exclusao_der_sp AS
            SELECT 
                gid,
                ST_Buffer(geometry, {BUFFER_EXCLUSAO_SP}) as geometry
            FROM malha_rodoviaria_der_sp
            WHERE eh_sp = true;
        """)
        
        # Criar índice espacial
        cursor.execute("""
            CREATE INDEX idx_buffer_exclusao_der_geom
            ON buffer_exclusao_der_sp
            USING GIST(geometry);
        """)
        
        conn.commit()
        
        # Contar buffers criados
        cursor.execute("SELECT COUNT(*) FROM buffer_exclusao_der_sp;")
        count = cursor.fetchone()[0]
        
        print(f"✓ Buffer de exclusão criado: {count:,} rodovias estaduais")
        
    except psycopg2.Error as e:
        print(f"✗ Erro ao criar buffer: {e}")
        conn.rollback()
        raise
    
    cursor.close()


def processar_vicinais_com_der(conn):
    """Processa e identifica estradas vicinais usando DER-SP como referência"""
    
    print("\nProcessando identificação de estradas vicinais...")
    print("=" * 70)
    
    cursor = conn.cursor()
    
    # Preparar listas para SQL
    incluir_str = "'" + "', '".join(HIGHWAY_INCLUIR) + "'"
    excluir_str = "'" + "', '".join(HIGHWAY_EXCLUIR) + "'"
    service_excluir_str = "'" + "', '".join(SERVICE_EXCLUIR) + "'"
    
    try:
        # Dropar tabela se existir
        cursor.execute("DROP TABLE IF EXISTS estradas_vicinais_municipais_sp_v2;")
        
        print("\n📋 CRITÉRIOS DE IDENTIFICAÇÃO:")
        print("-" * 70)
        print("✓ Incluir tipos de via:")
        for hw in HIGHWAY_INCLUIR:
            print(f"    - {hw}")
        
        print("\n✗ Excluir tipos de via:")
        for hw in HIGHWAY_EXCLUIR:
            print(f"    - {hw}")
        
        print("\n✗ Excluir tipos de serviço:")
        for sv in SERVICE_EXCLUIR:
            print(f"    - {sv}")
        
        print(f"\n📏 Comprimento mínimo: {COMPRIMENTO_MINIMO}m")
        print(f"🚫 Buffer exclusão DER-SP: {BUFFER_EXCLUSAO_SP}m")
        print(f"🏙️  Exclusão de áreas urbanas: SIM")
        
        print("\n⚙️  Executando query SQL...")
        print("-" * 70)
        
        # Query SQL com exclusão DER-SP
        sql = f"""
        CREATE TABLE estradas_vicinais_municipais_sp_v2 AS
        WITH 
        -- Passo 1: Filtrar OSM por tipo de via
        vias_osm AS (
            SELECT 
                osm_id,
                name,
                ref,
                highway,
                surface,
                service,
                way as geometry,
                ST_Length(way::geography) as comprimento_m
            FROM planet_osm_roads
            WHERE 
                -- Incluir apenas tipos desejados
                highway IN ({incluir_str})
                
                -- Excluir tipos principais
                AND highway NOT IN ({excluir_str})
                
                -- Excluir vias com ref de rodovias federais/estaduais
                AND (ref IS NULL OR ref !~ '^(BR|SP)-')
                
                -- Excluir tipos de serviço interno
                AND (service IS NULL OR service NOT IN ({service_excluir_str}))
                
                -- Comprimento mínimo
                AND ST_Length(way::geography) >= {COMPRIMENTO_MINIMO}
        ),
        
        -- Passo 2: Excluir vias que intersectam buffer DER-SP
        vias_fora_der AS (
            SELECT v.*
            FROM vias_osm v
            LEFT JOIN buffer_exclusao_der_sp b
                ON ST_Intersects(v.geometry, b.geometry)
            WHERE b.gid IS NULL  -- Mantém apenas que NÃO intersectam
        ),
        
        -- Passo 3: Excluir vias em áreas urbanas
        vias_rurais AS (
            SELECT v.*
            FROM vias_fora_der v
            LEFT JOIN areas_urbanas_sp u
                ON ST_Intersects(v.geometry, u.geometry)
            WHERE u.gid IS NULL  -- Mantém apenas rurais
        ),
        
        -- Passo 4: Associar ao município
        vicinais_finais AS (
            SELECT 
                v.osm_id,
                v.name as nome_via,
                v.ref,
                v.highway,
                v.surface as pavimento,
                v.comprimento_m,
                v.geometry,
                m.codigo_ibge,
                m.nome_munic as municipio,
                m.geometry as municipio_geom,
                -- Flag de validação
                true as validado_der
            FROM vias_rurais v
            INNER JOIN municipios_sp m
                ON ST_Intersects(v.geometry, m.geometry)
        )
        
        SELECT * FROM vicinais_finais;
        """
        
        cursor.execute(sql)
        
        # Criar índices
        print("  Criando índices espaciais...")
        
        cursor.execute("""
            CREATE INDEX idx_vicinais_v2_geom 
            ON estradas_vicinais_municipais_sp_v2 
            USING GIST(geometry);
        """)
        
        cursor.execute("""
            CREATE INDEX idx_vicinais_v2_municipio 
            ON estradas_vicinais_municipais_sp_v2(codigo_ibge);
        """)
        
        conn.commit()
        
        # Contar resultados
        cursor.execute("SELECT COUNT(*) FROM estradas_vicinais_municipais_sp_v2;")
        total_vicinais = cursor.fetchone()[0]
        
        cursor.execute("""
            SELECT SUM(comprimento_m) / 1000 
            FROM estradas_vicinais_municipais_sp_v2;
        """)
        total_km = cursor.fetchone()[0] or 0
        
        cursor.execute("""
            SELECT COUNT(DISTINCT codigo_ibge) 
            FROM estradas_vicinais_municipais_sp_v2;
        """)
        total_municipios = cursor.fetchone()[0]
        
        print("\n" + "=" * 70)
        print("✓ PROCESSAMENTO CONCLUÍDO!")
        print("=" * 70)
        print(f"  Estradas vicinais identificadas: {total_vicinais:>12,}")
        print(f"  Extensão total:                  {total_km:>12,.2f} km")
        print(f"  Municípios cobertos:             {total_municipios:>12,} / 645")
        
        cobertura_pct = (total_municipios / 645) * 100
        print(f"  Cobertura do estado:             {cobertura_pct:>12,.1f}%")
        
        return total_vicinais, total_km, total_municipios
        
    except psycopg2.Error as e:
        print(f"✗ Erro no processamento: {e}")
        conn.rollback()
        raise
    
    cursor.close()


def comparar_versoes(conn):
    """Compara resultados entre versão com e sem DER-SP"""
    
    print("\n" + "=" * 70)
    print("COMPARAÇÃO: Com DER-SP vs Sem DER-SP")
    print("=" * 70)
    
    cursor = conn.cursor()
    
    try:
        # Verificar se versão antiga existe
        cursor.execute("""
            SELECT EXISTS (
                SELECT FROM information_schema.tables 
                WHERE table_name = 'estradas_vicinais_municipais_sp'
            );
        """)
        
        if not cursor.fetchone()[0]:
            print("⚠ Versão anterior não encontrada para comparação")
            return
        
        # Estatísticas versão antiga (sem DER)
        cursor.execute("""
            SELECT 
                COUNT(*) as total,
                SUM(comprimento_m) / 1000 as km_total
            FROM estradas_vicinais_municipais_sp;
        """)
        v1_stats = cursor.fetchone()
        
        # Estatísticas versão nova (com DER)
        cursor.execute("""
            SELECT 
                COUNT(*) as total,
                SUM(comprimento_m) / 1000 as km_total
            FROM estradas_vicinais_municipais_sp_v2;
        """)
        v2_stats = cursor.fetchone()
        
        print("\n📊 ESTATÍSTICAS COMPARATIVAS:")
        print("-" * 70)
        
        print(f"\nVersão 1 (sem DER-SP):")
        print(f"  Segmentos: {v1_stats[0]:>12,}")
        print(f"  Extensão:  {v1_stats[1]:>12,.2f} km")
        
        print(f"\nVersão 2 (com DER-SP):")
        print(f"  Segmentos: {v2_stats[0]:>12,}")
        print(f"  Extensão:  {v2_stats[1]:>12,.2f} km")
        
        # Diferença
        diff_segmentos = v1_stats[0] - v2_stats[0]
        diff_km = v1_stats[1] - v2_stats[1]
        diff_pct = (diff_segmentos / v1_stats[0]) * 100 if v1_stats[0] > 0 else 0
        
        print(f"\nDiferença (excluídos pelo filtro DER-SP):")
        print(f"  Segmentos: {diff_segmentos:>12,} ({diff_pct:.1f}%)")
        print(f"  Extensão:  {diff_km:>12,.2f} km")
        
        if diff_segmentos > 0:
            print(f"\n✓ DER-SP identificou e excluiu {diff_segmentos:,} segmentos")
            print(f"  de rodovias estaduais que estavam no OSM")
        
    except psycopg2.Error as e:
        print(f"✗ Erro na comparação: {e}")
    
    cursor.close()


def gerar_estatisticas_municipais(conn):
    """Gera estatísticas por município"""
    
    print("\n" + "=" * 70)
    print("ESTATÍSTICAS POR MUNICÍPIO")
    print("=" * 70)
    
    cursor = conn.cursor()
    
    try:
        # Criar tabela de estatísticas
        cursor.execute("DROP TABLE IF EXISTS estatisticas_municipios_v2;")
        
        cursor.execute("""
            CREATE TABLE estatisticas_municipios_v2 AS
            SELECT 
                m.codigo_ibge,
                m.nome_munic as municipio,
                COUNT(v.osm_id) as num_vicinais,
                COALESCE(SUM(v.comprimento_m) / 1000, 0) as extensao_km,
                COALESCE(AVG(v.comprimento_m), 0) as comprimento_medio_m,
                -- Distribuição por tipo
                COUNT(CASE WHEN v.highway = 'track' THEN 1 END) as num_track,
                COUNT(CASE WHEN v.highway = 'unclassified' THEN 1 END) as num_unclassified,
                COUNT(CASE WHEN v.highway = 'tertiary' THEN 1 END) as num_tertiary,
                COUNT(CASE WHEN v.highway = 'service' THEN 1 END) as num_service,
                -- Densidade
                ST_Area(m.geometry) / 1000000 as area_km2,
                COALESCE(SUM(v.comprimento_m) / 1000, 0) / (ST_Area(m.geometry) / 1000000) as densidade_km_por_km2,
                m.geometry
            FROM municipios_sp m
            LEFT JOIN estradas_vicinais_municipais_sp_v2 v
                ON m.codigo_ibge = v.codigo_ibge
            GROUP BY m.codigo_ibge, m.nome_munic, m.geometry;
        """)
        
        conn.commit()
        
        # Top 10 municípios
        print("\n📊 TOP 10 MUNICÍPIOS POR EXTENSÃO DE VICINAIS:")
        print("-" * 70)
        
        cursor.execute("""
            SELECT 
                municipio,
                num_vicinais,
                extensao_km,
                densidade_km_por_km2
            FROM estatisticas_municipios_v2
            WHERE num_vicinais > 0
            ORDER BY extensao_km DESC
            LIMIT 10;
        """)
        
        print(f"{'Município':<30} {'Vicinais':>10} {'Extensão (km)':>15} {'Densidade':>12}")
        print("-" * 70)
        
        for row in cursor.fetchall():
            print(f"{row[0]:<30} {row[1]:>10,} {row[2]:>15,.2f} {row[3]:>12,.3f}")
        
        # Municípios sem cobertura
        cursor.execute("""
            SELECT COUNT(*) 
            FROM estatisticas_municipios_v2 
            WHERE num_vicinais = 0;
        """)
        sem_cobertura = cursor.fetchone()[0]
        
        print(f"\n⚠ Municípios sem vicinais identificadas: {sem_cobertura}")
        
        print("\n✓ Estatísticas municipais salvas em: estatisticas_municipios_v2")
        
    except psycopg2.Error as e:
        print(f"✗ Erro ao gerar estatísticas: {e}")
        conn.rollback()
    
    cursor.close()


def exportar_resultados(conn):
    """Exporta resultados para CSV e Shapefile"""
    
    print("\n" + "=" * 70)
    print("EXPORTANDO RESULTADOS")
    print("=" * 70)
    
    # Criar diretórios
    resultados_dir = Path(__file__).parent.parent / "resultados"
    resultados_dir.mkdir(exist_ok=True)
    
    engine = create_engine(DB_CONNECTION_STRING)
    
    try:
        # Exportar vicinais (CSV)
        print("\n1. Exportando vicinais para CSV...")
        
        df_vicinais = pd.read_sql("""
            SELECT 
                osm_id,
                nome_via,
                ref,
                highway,
                pavimento,
                comprimento_m,
                codigo_ibge,
                municipio
            FROM estradas_vicinais_municipais_sp_v2
            ORDER BY municipio, comprimento_m DESC;
        """, engine)
        
        csv_path = resultados_dir / "vicinais_municipais_sp_v2.csv"
        df_vicinais.to_csv(csv_path, index=False, encoding='utf-8-sig')
        print(f"  ✓ {csv_path}")
        print(f"    Registros: {len(df_vicinais):,}")
        
        # Exportar estatísticas (CSV)
        print("\n2. Exportando estatísticas municipais para CSV...")
        
        df_stats = pd.read_sql("""
            SELECT 
                codigo_ibge,
                municipio,
                num_vicinais,
                extensao_km,
                comprimento_medio_m,
                num_track,
                num_unclassified,
                num_tertiary,
                num_service,
                area_km2,
                densidade_km_por_km2
            FROM estatisticas_municipios_v2
            ORDER BY extensao_km DESC;
        """, engine)
        
        csv_stats_path = resultados_dir / "estatisticas_municipios_v2.csv"
        df_stats.to_csv(csv_stats_path, index=False, encoding='utf-8-sig')
        print(f"  ✓ {csv_stats_path}")
        print(f"    Municípios: {len(df_stats):,}")
        
        # Exportar shapefile (opcional - requer geometria)
        print("\n3. Exportando shapefile...")
        
        gdf_vicinais = gpd.read_postgis("""
            SELECT * 
            FROM estradas_vicinais_municipais_sp_v2
            LIMIT 10000;  -- Limitar para exemplo
        """, engine, geom_col='geometry')
        
        shp_path = resultados_dir / "vicinais_municipais_sp_v2.shp"
        gdf_vicinais.to_file(shp_path, encoding='utf-8')
        print(f"  ✓ {shp_path}")
        print(f"    Registros: {len(gdf_vicinais):,} (amostra)")
        
        print("\n✓ Exportação concluída!")
        
    except Exception as e:
        print(f"✗ Erro na exportação: {e}")
    
    engine.dispose()


def main():
    """Função principal"""
    
    print("=" * 70)
    print("IDENTIFICAÇÃO DE ESTRADAS VICINAIS - COM VALIDAÇÃO DER-SP")
    print("=" * 70)
    print()
    
    # Conectar ao banco
    conn = conectar_bd()
    
    # Verificar tabelas
    verificar_tabelas_necessarias(conn)
    
    # Criar buffer de exclusão
    criar_buffer_exclusao_der(conn)
    
    # Processar vicinais
    processar_vicinais_com_der(conn)
    
    # Comparar versões
    comparar_versoes(conn)
    
    # Gerar estatísticas
    gerar_estatisticas_municipais(conn)
    
    # Exportar resultados
    exportar_resultados(conn)
    
    print("\n" + "=" * 70)
    print("✓ PROCESSAMENTO COMPLETO!")
    print("=" * 70)
    print("\nTabelas criadas:")
    print("  - estradas_vicinais_municipais_sp_v2")
    print("  - estatisticas_municipios_v2")
    print("  - buffer_exclusao_der_sp")
    
    print("\nArquivos exportados:")
    print("  - resultados/vicinais_municipais_sp_v2.csv")
    print("  - resultados/estatisticas_municipios_v2.csv")
    print("  - resultados/vicinais_municipais_sp_v2.shp")
    
    # Fechar conexão
    conn.close()


if __name__ == "__main__":
    main()
