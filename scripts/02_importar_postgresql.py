#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script 02: Importar Dados para PostgreSQL
Projeto: Identificação de Estradas Vicinais Municipais - São Paulo

Este script importa dados geoespaciais para PostgreSQL/PostGIS:
- Limites municipais (IBGE)
- Setores censitários (áreas urbanas)
- Reprojeção para SIRGAS 2000 / UTM 23S

Pré-requisito: OSM já importado via osm2pgsql

Autor: [Nome]
Data: 25/11/2025
"""

import sys
from pathlib import Path
import geopandas as gpd
from sqlalchemy import create_engine, text
import psycopg2

# Importar configurações
sys.path.append(str(Path(__file__).parent))
from config import (
    DB_CONFIG, DB_CONNECTION_STRING,
    IBGE_DIR, AREAS_URBANAS_DIR,
    EPSG_TARGET, TABELAS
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


def verificar_postgis(conn):
    """Verifica se PostGIS está instalado"""
    cursor = conn.cursor()
    
    try:
        cursor.execute("SELECT PostGIS_Version();")
        version = cursor.fetchone()[0]
        print(f"✓ PostGIS instalado: {version}")
        cursor.close()
        return True
    except psycopg2.Error:
        print("✗ PostGIS não está instalado!")
        print("Execute no PostgreSQL:")
        print("  CREATE EXTENSION postgis;")
        cursor.close()
        return False


def buscar_shapefile(diretorio: Path, padrao: str):
    """Busca arquivo shapefile em diretório"""
    shapefiles = list(diretorio.rglob(padrao))
    
    if not shapefiles:
        print(f"✗ Shapefile não encontrado: {padrao} em {diretorio}")
        return None
    
    if len(shapefiles) > 1:
        print(f"⚠ Múltiplos shapefiles encontrados, usando: {shapefiles[0]}")
    
    return shapefiles[0]


def importar_municipios(engine):
    """Importa limites municipais de São Paulo"""
    
    print("\n" + "="*70)
    print("IMPORTANDO LIMITES MUNICIPAIS")
    print("="*70)
    
    # Buscar shapefile
    shp_path = buscar_shapefile(IBGE_DIR, "SP_Municipios*.shp")
    
    if not shp_path:
        print("✗ Arquivo de municípios não encontrado!")
        print("Certifique-se de ter executado: python scripts/01_download_dados.py")
        return False
    
    print(f"Lendo: {shp_path.name}")
    
    try:
        # Ler shapefile
        gdf = gpd.read_file(shp_path, encoding='utf-8')
        
        print(f"✓ Municípios lidos: {len(gdf)}")
        print(f"  CRS original: {gdf.crs}")
        
        # Reprojetar para SIRGAS 2000 / UTM 23S
        if gdf.crs.to_epsg() != EPSG_TARGET:
            print(f"  Reprojetando para EPSG:{EPSG_TARGET}...")
            gdf = gdf.to_crs(epsg=EPSG_TARGET)
        
        # Renomear colunas para padrão
        colunas_map = {}
        for col in gdf.columns:
            col_lower = col.lower()
            if 'cd_mun' in col_lower or 'cod_mun' in col_lower:
                colunas_map[col] = 'cd_mun'
            elif 'nm_mun' in col_lower or 'nome_mun' in col_lower:
                colunas_map[col] = 'nm_mun'
        
        if colunas_map:
            gdf = gdf.rename(columns=colunas_map)
        
        # Verificar colunas essenciais
        if 'cd_mun' not in gdf.columns or 'nm_mun' not in gdf.columns:
            print("⚠ Colunas esperadas não encontradas. Colunas disponíveis:")
            print(f"  {list(gdf.columns)}")
            print("\nUsando colunas existentes...")
        
        # Adicionar coluna de área
        gdf['area_km2'] = gdf.geometry.area / 1_000_000
        
        # Importar para PostgreSQL
        print(f"  Importando para tabela '{TABELAS['municipios']}'...")
        gdf.to_postgis(
            TABELAS['municipios'],
            engine,
            if_exists='replace',
            index=False
        )
        
        print(f"✓ Municípios importados com sucesso!")
        print(f"  Total: {len(gdf)} municípios")
        print(f"  Área total: {gdf['area_km2'].sum():,.2f} km²")
        
        return True
        
    except Exception as e:
        print(f"✗ Erro ao importar municípios: {e}")
        import traceback
        traceback.print_exc()
        return False


def importar_setores_censitarios(engine):
    """Importa setores censitários e cria áreas urbanas"""
    
    print("\n" + "="*70)
    print("IMPORTANDO SETORES CENSITÁRIOS E CRIANDO ÁREAS URBANAS")
    print("="*70)
    
    # Buscar shapefile
    shp_path = buscar_shapefile(IBGE_DIR, "*setor*.shp")
    
    if not shp_path:
        print("✗ Arquivo de setores censitários não encontrado!")
        return False
    
    print(f"Lendo: {shp_path.name}")
    
    try:
        # Ler shapefile
        gdf = gpd.read_file(shp_path, encoding='utf-8')
        
        print(f"✓ Setores lidos: {len(gdf)}")
        print(f"  CRS original: {gdf.crs}")
        
        # Reprojetar
        if gdf.crs.to_epsg() != EPSG_TARGET:
            print(f"  Reprojetando para EPSG:{EPSG_TARGET}...")
            gdf = gdf.to_crs(epsg=EPSG_TARGET)
        
        # Identificar coluna de situação (urbano/rural)
        col_situacao = None
        for col in gdf.columns:
            if 'situacao' in col.lower() or 'sit_' in col.lower():
                col_situacao = col
                break
        
        if not col_situacao:
            print("⚠ Coluna de situação não encontrada. Colunas disponíveis:")
            print(f"  {list(gdf.columns)}")
            print("\nTentando identificar setores urbanos por outras características...")
            # Estratégia alternativa: assumir que setores menores são urbanos
            gdf['area_m2'] = gdf.geometry.area
            limite_area_urbana = gdf['area_m2'].quantile(0.25)  # 25% menores
            gdf_urbano = gdf[gdf['area_m2'] <= limite_area_urbana].copy()
        else:
            print(f"  Coluna de situação: {col_situacao}")
            print(f"  Valores únicos: {gdf[col_situacao].unique()}")
            
            # Filtrar setores urbanos
            # Valores típicos: 1=urbano, 2=rural, 3=aglomerado rural
            valores_urbanos = [1, '1', 'URBANO', 'URBANA', 'U']
            gdf_urbano = gdf[gdf[col_situacao].isin(valores_urbanos)].copy()
        
        print(f"✓ Setores urbanos identificados: {len(gdf_urbano)}")
        
        if len(gdf_urbano) == 0:
            print("✗ Nenhum setor urbano identificado!")
            return False
        
        # Dissolver setores urbanos por município para criar áreas urbanas
        print("  Dissolvendo setores por município...")
        
        # Identificar coluna de código municipal
        col_mun = None
        for col in gdf_urbano.columns:
            if 'cd_mun' in col.lower() or 'cod_mun' in col.lower():
                col_mun = col
                break
        
        if not col_mun:
            print("⚠ Coluna de município não encontrada")
            print("  Criando áreas urbanas sem dissolução...")
            areas_urbanas = gdf_urbano[['geometry']].copy()
        else:
            print(f"  Dissolvendo por: {col_mun}")
            areas_urbanas = gdf_urbano.dissolve(by=col_mun)
            areas_urbanas = areas_urbanas.reset_index()
        
        # Simplificar geometrias para melhor performance
        print("  Simplificando geometrias...")
        areas_urbanas['geometry'] = areas_urbanas.geometry.simplify(
            tolerance=50,  # 50 metros
            preserve_topology=True
        )
        
        # Importar para PostgreSQL
        print(f"  Importando para tabela '{TABELAS['areas_urbanas']}'...")
        areas_urbanas.to_postgis(
            TABELAS['areas_urbanas'],
            engine,
            if_exists='replace',
            index=True,
            index_label='gid'
        )
        
        print(f"✓ Áreas urbanas criadas com sucesso!")
        print(f"  Total: {len(areas_urbanas)} polígonos")
        
        return True
        
    except Exception as e:
        print(f"✗ Erro ao processar setores: {e}")
        import traceback
        traceback.print_exc()
        return False


def criar_indices(conn):
    """Cria índices espaciais nas tabelas"""
    
    print("\n" + "="*70)
    print("CRIANDO ÍNDICES ESPACIAIS")
    print("="*70)
    
    cursor = conn.cursor()
    
    indices = [
        (TABELAS['municipios'], 'geom', 'idx_municipios_geom'),
        (TABELAS['areas_urbanas'], 'geometry', 'idx_areas_urbanas_geom'),
    ]
    
    for tabela, coluna_geom, nome_indice in indices:
        try:
            # Verificar se índice já existe
            cursor.execute(f"""
                SELECT EXISTS (
                    SELECT 1 FROM pg_indexes 
                    WHERE indexname = '{nome_indice}'
                );
            """)
            
            if cursor.fetchone()[0]:
                print(f"  ✓ Índice já existe: {nome_indice}")
                continue
            
            # Criar índice
            print(f"  Criando índice: {nome_indice}...")
            cursor.execute(f"""
                CREATE INDEX {nome_indice}
                ON {tabela}
                USING GIST({coluna_geom});
            """)
            conn.commit()
            print(f"  ✓ Índice criado: {nome_indice}")
            
        except psycopg2.Error as e:
            print(f"  ✗ Erro ao criar índice {nome_indice}: {e}")
            conn.rollback()
    
    cursor.close()
    print("✓ Índices espaciais criados")


def verificar_osm_importado(conn):
    """Verifica se dados OSM foram importados via osm2pgsql"""
    
    print("\n" + "="*70)
    print("VERIFICANDO IMPORTAÇÃO OSM")
    print("="*70)
    
    cursor = conn.cursor()
    
    try:
        cursor.execute(f"""
            SELECT EXISTS (
                SELECT FROM information_schema.tables 
                WHERE table_name = '{TABELAS['osm_roads']}'
            );
        """)
        
        existe = cursor.fetchone()[0]
        
        if existe:
            cursor.execute(f"SELECT COUNT(*) FROM {TABELAS['osm_roads']};")
            total = cursor.fetchone()[0]
            print(f"✓ Tabela OSM encontrada: {TABELAS['osm_roads']}")
            print(f"  Total de vias: {total:,}")
        else:
            print(f"✗ Tabela OSM não encontrada: {TABELAS['osm_roads']}")
            print("\nVocê precisa importar os dados OSM usando osm2pgsql:")
            print("\n  osm2pgsql -c -d estradas_vicinais -U postgres \\")
            print("    --hstore-all \\")
            print("    dados/osm/brazil-latest.osm.pbf")
            print("\nOu ajustar o nome da tabela em scripts/config.py")
        
        cursor.close()
        return existe
        
    except psycopg2.Error as e:
        print(f"✗ Erro ao verificar OSM: {e}")
        cursor.close()
        return False


def gerar_resumo(conn):
    """Gera resumo das tabelas importadas"""
    
    print("\n" + "="*70)
    print("RESUMO DA IMPORTAÇÃO")
    print("="*70)
    
    cursor = conn.cursor()
    
    # Contar registros
    tabelas_info = [
        (TABELAS['municipios'], 'Municípios SP'),
        (TABELAS['areas_urbanas'], 'Áreas Urbanas'),
        (TABELAS['osm_roads'], 'Vias OSM (roads)'),
    ]
    
    for tabela, descricao in tabelas_info:
        try:
            cursor.execute(f"SELECT COUNT(*) FROM {tabela};")
            total = cursor.fetchone()[0]
            status = "✓" if total > 0 else "✗"
            print(f"{status} {descricao:20s}: {total:>10,} registros")
        except psycopg2.Error:
            print(f"✗ {descricao:20s}: Tabela não encontrada")
    
    cursor.close()
    print("="*70)


def main():
    """Função principal"""
    
    print("="*70)
    print("IMPORTAÇÃO DE DADOS PARA POSTGRESQL")
    print("="*70)
    print()
    
    # Conectar ao banco
    conn = conectar_bd()
    
    # Verificar PostGIS
    if not verificar_postgis(conn):
        conn.close()
        sys.exit(1)
    
    # Criar engine SQLAlchemy
    engine = create_engine(DB_CONNECTION_STRING)
    
    # Importar dados
    sucesso_municipios = importar_municipios(engine)
    sucesso_setores = importar_setores_censitarios(engine)
    
    if sucesso_municipios and sucesso_setores:
        # Criar índices
        criar_indices(conn)
        
        # Verificar OSM
        verificar_osm_importado(conn)
        
        # Resumo final
        gerar_resumo(conn)
        
        print("\n" + "="*70)
        print("✓ IMPORTAÇÃO CONCLUÍDA COM SUCESSO!")
        print("="*70)
        print("\nPróximo passo:")
        print("  python scripts/03_processar_vicinais.py")
    else:
        print("\n" + "="*70)
        print("✗ IMPORTAÇÃO INCOMPLETA")
        print("="*70)
        print("\nVerifique os erros acima e tente novamente.")
    
    # Fechar conexões
    conn.close()
    engine.dispose()


if __name__ == "__main__":
    main()
