#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script: Importar Malha Rodoviária DER-SP
Projeto: Identificação de Estradas Vicinais Municipais - São Paulo

Este script importa a malha rodoviária oficial do DER-SP (Departamento de
Estradas de Rodagem de São Paulo) para o PostgreSQL/PostGIS.

A malha do DER-SP contém:
- Rodovias estaduais (SPs)
- Classificação funcional oficial
- Jurisdição (estadual/federal/municipal)
- Situação do pavimento

Será usado para:
1. Validação dos dados OSM
2. Identificação precisa de rodovias estaduais
3. Cruzamento com vicinais identificadas
4. Análise de completude do OSM

Autor: [Nome]
Data: 25/11/2025
"""

import sys
from pathlib import Path
import geopandas as gpd
from sqlalchemy import create_engine
import psycopg2

# Importar configurações
sys.path.append(str(Path(__file__).parent))
from config import (
    DB_CONFIG, DB_CONNECTION_STRING,
    EPSG_TARGET, TABELAS
)

# Diretório dos dados DER
DER_DIR = Path(__file__).parent.parent / "dados" / "der" / "MALHA_RODOVIARIA"


def conectar_bd():
    """Estabelece conexão com PostgreSQL"""
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        print("✓ Conexão com banco de dados estabelecida")
        return conn
    except psycopg2.Error as e:
        print(f"✗ Erro ao conectar ao banco: {e}")
        sys.exit(1)


def buscar_shapefile_der():
    """Busca shapefile da malha rodoviária DER-SP"""
    
    print(f"\nBuscando shapefiles em: {DER_DIR}")
    print("-" * 70)
    
    if not DER_DIR.exists():
        print(f"✗ Diretório não encontrado: {DER_DIR}")
        return None
    
    # Buscar todos os shapefiles
    shapefiles = list(DER_DIR.rglob("*.shp"))
    
    if not shapefiles:
        print(f"✗ Nenhum shapefile encontrado em {DER_DIR}")
        print("\nArquivos encontrados:")
        for arquivo in DER_DIR.rglob("*"):
            if arquivo.is_file():
                print(f"  - {arquivo.name}")
        return None
    
    print(f"✓ Shapefiles encontrados: {len(shapefiles)}")
    for i, shp in enumerate(shapefiles, 1):
        print(f"  {i}. {shp.name}")
    
    # Se houver múltiplos, tentar identificar o principal
    if len(shapefiles) == 1:
        return shapefiles[0]
    
    # Priorizar nomes comuns
    prioridade = ['malha', 'rodovia', 'estrada', 'viaria', 'rede']
    for termo in prioridade:
        for shp in shapefiles:
            if termo.lower() in shp.stem.lower():
                print(f"\n→ Selecionado: {shp.name}")
                return shp
    
    # Se não encontrou, usar o primeiro
    print(f"\n→ Usando: {shapefiles[0].name}")
    return shapefiles[0]


def analisar_estrutura_shapefile(shp_path):
    """Analisa estrutura e atributos do shapefile"""
    
    print(f"\nAnalisando estrutura do shapefile...")
    print("-" * 70)
    
    try:
        gdf = gpd.read_file(shp_path, rows=5)  # Ler apenas 5 linhas
        
        print(f"✓ Shapefile lido com sucesso")
        print(f"\n📊 INFORMAÇÕES GERAIS:")
        print(f"  - Total de registros: [carregar todos para contar]")
        print(f"  - CRS: {gdf.crs}")
        print(f"  - Tipo de geometria: {gdf.geometry.geom_type.unique()}")
        print(f"  - Bounds: {gdf.total_bounds}")
        
        print(f"\n📋 COLUNAS DISPONÍVEIS ({len(gdf.columns)}):")
        for i, col in enumerate(gdf.columns, 1):
            tipo = gdf[col].dtype
            print(f"  {i:2d}. {col:30s} ({tipo})")
        
        print(f"\n🔍 AMOSTRA DE DADOS (5 primeiras linhas):")
        print("-" * 70)
        
        # Selecionar colunas importantes para mostrar
        colunas_importantes = []
        termos_chave = ['nome', 'rodov', 'sp', 'br', 'jurisd', 'tipo', 
                        'classe', 'pavimen', 'situac', 'gestao']
        
        for col in gdf.columns:
            if col != 'geometry':
                col_lower = col.lower()
                if any(termo in col_lower for termo in termos_chave):
                    colunas_importantes.append(col)
        
        if colunas_importantes:
            print(gdf[colunas_importantes].head())
        else:
            # Mostrar todas exceto geometry
            cols_mostrar = [c for c in gdf.columns if c != 'geometry'][:10]
            print(gdf[cols_mostrar].head())
        
        return gdf
        
    except Exception as e:
        print(f"✗ Erro ao analisar shapefile: {e}")
        import traceback
        traceback.print_exc()
        return None


def importar_malha_der(engine, shp_path):
    """Importa malha rodoviária DER-SP para PostgreSQL"""
    
    print(f"\nImportando malha rodoviária DER-SP...")
    print("-" * 70)
    
    try:
        # Ler shapefile completo
        print("Lendo shapefile completo...")
        gdf = gpd.read_file(shp_path, encoding='utf-8')
        
        print(f"✓ Registros lidos: {len(gdf):,}")
        print(f"  CRS original: {gdf.crs}")
        
        # Reprojetar se necessário
        if gdf.crs.to_epsg() != EPSG_TARGET:
            print(f"  Reprojetando para EPSG:{EPSG_TARGET}...")
            gdf = gdf.to_crs(epsg=EPSG_TARGET)
        
        # Padronizar nomes de colunas (lowercase)
        gdf.columns = [col.lower() for col in gdf.columns]
        
        # Adicionar coluna de comprimento
        print("  Calculando comprimentos...")
        gdf['comprimento_m'] = gdf.geometry.length
        
        # Identificar rodovias estaduais (SPs)
        print("  Identificando rodovias estaduais...")
        
        # Tentar encontrar coluna com nome/código da rodovia
        col_rodovia = None
        for col in gdf.columns:
            if any(termo in col for termo in ['nome', 'rodov', 'codigo', 'sigla']):
                col_rodovia = col
                break
        
        if col_rodovia:
            # Identificar SPs
            gdf['eh_sp'] = gdf[col_rodovia].astype(str).str.contains(
                'SP-|SP |SP', 
                case=False, 
                na=False
            )
            num_sps = gdf['eh_sp'].sum()
            print(f"  → Rodovias SP identificadas: {num_sps:,}")
        
        # Importar para PostgreSQL
        tabela_nome = 'malha_rodoviaria_der_sp'
        print(f"\n  Importando para tabela '{tabela_nome}'...")
        
        gdf.to_postgis(
            tabela_nome,
            engine,
            if_exists='replace',
            index=True,
            index_label='gid'
        )
        
        print(f"✓ Malha DER-SP importada com sucesso!")
        print(f"  Tabela: {tabela_nome}")
        print(f"  Registros: {len(gdf):,}")
        print(f"  Extensão total: {gdf['comprimento_m'].sum() / 1000:,.2f} km")
        
        # Estatísticas por tipo (se disponível)
        if col_rodovia:
            print(f"\n📊 ESTATÍSTICAS:")
            print(f"  Coluna de referência: {col_rodovia}")
            print(f"\nTop 10 rodovias por extensão:")
            
            stats = gdf.groupby(col_rodovia).agg({
                'comprimento_m': 'sum'
            }).sort_values('comprimento_m', ascending=False)
            
            for i, (rodovia, row) in enumerate(stats.head(10).iterrows(), 1):
                km = row['comprimento_m'] / 1000
                print(f"  {i:2d}. {rodovia:20s}: {km:>10,.2f} km")
        
        return tabela_nome
        
    except Exception as e:
        print(f"✗ Erro ao importar malha DER-SP: {e}")
        import traceback
        traceback.print_exc()
        return None


def criar_indice_espacial(conn, tabela):
    """Cria índice espacial na tabela DER"""
    
    print(f"\nCriando índice espacial...")
    
    cursor = conn.cursor()
    nome_indice = f'idx_{tabela}_geom'
    
    try:
        cursor.execute(f"""
            CREATE INDEX IF NOT EXISTS {nome_indice}
            ON {tabela}
            USING GIST(geometry);
        """)
        conn.commit()
        print(f"✓ Índice criado: {nome_indice}")
        
    except psycopg2.Error as e:
        print(f"✗ Erro ao criar índice: {e}")
        conn.rollback()
    
    cursor.close()


def comparar_com_osm(conn):
    """Compara malha DER-SP com dados OSM"""
    
    print("\n" + "="*70)
    print("COMPARAÇÃO DER-SP vs OSM")
    print("="*70)
    
    cursor = conn.cursor()
    
    try:
        # Verificar se tabela OSM existe
        cursor.execute("""
            SELECT EXISTS (
                SELECT FROM information_schema.tables 
                WHERE table_name = 'planet_osm_roads'
            );
        """)
        
        if not cursor.fetchone()[0]:
            print("⚠ Tabela OSM não encontrada. Comparação não disponível.")
            return
        
        # Contar rodovias estaduais no OSM
        print("\n📊 Rodovias Estaduais (SP-*):")
        print("-" * 70)
        
        cursor.execute("""
            SELECT 
                COUNT(*) as total,
                SUM(ST_Length(way::geography)) / 1000 as km_total
            FROM planet_osm_roads
            WHERE ref ~ '^SP-';
        """)
        
        osm_stats = cursor.fetchone()
        
        # Contar na malha DER
        cursor.execute("""
            SELECT 
                COUNT(*) as total,
                SUM(comprimento_m) / 1000 as km_total
            FROM malha_rodoviaria_der_sp
            WHERE eh_sp = true;
        """)
        
        der_stats = cursor.fetchone()
        
        print(f"OpenStreetMap:")
        print(f"  Segmentos: {osm_stats[0]:>10,}")
        print(f"  Extensão:  {osm_stats[1]:>10,.2f} km")
        
        print(f"\nDER-SP (Oficial):")
        print(f"  Segmentos: {der_stats[0]:>10,}")
        print(f"  Extensão:  {der_stats[1]:>10,.2f} km")
        
        # Calcular cobertura
        if der_stats[1] and der_stats[1] > 0:
            cobertura = (osm_stats[1] / der_stats[1]) * 100
            print(f"\nCobertura OSM: {cobertura:.1f}%")
            
            if cobertura > 95:
                print("  ✓ Excelente cobertura!")
            elif cobertura > 80:
                print("  ✓ Boa cobertura")
            elif cobertura > 60:
                print("  ⚠ Cobertura moderada")
            else:
                print("  ⚠ Cobertura baixa")
        
    except psycopg2.Error as e:
        print(f"✗ Erro na comparação: {e}")
    
    cursor.close()


def gerar_relatorio_der(conn):
    """Gera relatório sobre a malha DER-SP"""
    
    print("\n" + "="*70)
    print("RELATÓRIO MALHA DER-SP")
    print("="*70)
    
    cursor = conn.cursor()
    
    try:
        # Estatísticas gerais
        cursor.execute("""
            SELECT 
                COUNT(*) as total_segmentos,
                SUM(comprimento_m) / 1000 as extensao_total_km,
                AVG(comprimento_m) as comprimento_medio_m,
                MIN(comprimento_m) as comprimento_min_m,
                MAX(comprimento_m) as comprimento_max_m
            FROM malha_rodoviaria_der_sp;
        """)
        
        stats = cursor.fetchone()
        
        print(f"\n📊 ESTATÍSTICAS GERAIS:")
        print(f"  Total de segmentos:     {stats[0]:>12,}")
        print(f"  Extensão total:         {stats[1]:>12,.2f} km")
        print(f"  Comprimento médio:      {stats[2]:>12,.2f} m")
        print(f"  Comprimento mínimo:     {stats[3]:>12,.2f} m")
        print(f"  Comprimento máximo:     {stats[4]:>12,.2f} m")
        
        # Verificar se há classificação por jurisdição
        cursor.execute("""
            SELECT column_name 
            FROM information_schema.columns 
            WHERE table_name = 'malha_rodoviaria_der_sp'
            AND column_name LIKE '%jurisd%';
        """)
        
        col_jurisd = cursor.fetchone()
        
        if col_jurisd:
            col_nome = col_jurisd[0]
            print(f"\n📋 DISTRIBUIÇÃO POR JURISDIÇÃO:")
            print(f"  (Coluna: {col_nome})")
            
            cursor.execute(f"""
                SELECT 
                    {col_nome},
                    COUNT(*) as num_segmentos,
                    SUM(comprimento_m) / 1000 as km_total
                FROM malha_rodoviaria_der_sp
                GROUP BY {col_nome}
                ORDER BY km_total DESC;
            """)
            
            for row in cursor.fetchall():
                print(f"  {row[0]:30s}: {row[1]:>6,} segmentos | {row[2]:>10,.2f} km")
        
    except psycopg2.Error as e:
        print(f"✗ Erro ao gerar relatório: {e}")
    
    cursor.close()


def main():
    """Função principal"""
    
    print("="*70)
    print("IMPORTAÇÃO MALHA RODOVIÁRIA DER-SP")
    print("="*70)
    print()
    
    # Buscar shapefile
    shp_path = buscar_shapefile_der()
    
    if not shp_path:
        print("\n✗ Shapefile não encontrado!")
        print(f"\nCertifique-se de que os arquivos estão em:")
        print(f"  {DER_DIR}")
        sys.exit(1)
    
    # Analisar estrutura
    gdf_amostra = analisar_estrutura_shapefile(shp_path)
    
    if gdf_amostra is None:
        sys.exit(1)
    
    # Perguntar se deseja continuar com importação
    print("\n" + "="*70)
    print("Deseja importar para PostgreSQL? (s/n): ", end='')
    resposta = input().lower()
    
    if resposta != 's':
        print("Importação cancelada.")
        return
    
    # Conectar ao banco
    conn = conectar_bd()
    engine = create_engine(DB_CONNECTION_STRING)
    
    # Importar
    tabela_nome = importar_malha_der(engine, shp_path)
    
    if tabela_nome:
        # Criar índice
        criar_indice_espacial(conn, tabela_nome)
        
        # Gerar relatório
        gerar_relatorio_der(conn)
        
        # Comparar com OSM
        comparar_com_osm(conn)
        
        print("\n" + "="*70)
        print("✓ IMPORTAÇÃO CONCLUÍDA COM SUCESSO!")
        print("="*70)
        print(f"\nTabela criada: {tabela_nome}")
        print("\nPróximos passos:")
        print("  1. Usar DER-SP para validação das vicinais")
        print("  2. Excluir rodovias estaduais oficiais")
        print("  3. Comparar com classificação OSM")
    
    # Fechar conexões
    conn.close()
    engine.dispose()


if __name__ == "__main__":
    main()
