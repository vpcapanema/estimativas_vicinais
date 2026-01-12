#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script 04: Processamento Simples de Vicinais - Por Exclusão Espacial
Projeto: Identificação de Estradas Vicinais Municipais - São Paulo

Abordagem simplificada:
1. Pega TODAS as vias do OSM (sem filtro de tipo)
2. Remove apenas:
   - Sobreposições com malha DER-SP (buffer 50m)
   - Ruas em áreas urbanas
3. O que sobra = vicinais municipais

Autor: Sistema
Data: 11/01/2026
"""

import sys
from pathlib import Path
import psycopg2
from sqlalchemy import create_engine
import geopandas as gpd
import time

# Importar configurações
sys.path.append(str(Path(__file__).parent))
from config import DB_CONFIG, DB_CONNECTION_STRING

# Parâmetros
BUFFER_DER_METROS = 50  # Buffer ao redor de rodovias DER-SP
COMPRIMENTO_MINIMO = 100  # metros (mais permissivo)
OUTPUT_DIR = Path(__file__).parent.parent / "resultados"
OUTPUT_GPKG = OUTPUT_DIR / "vicinais_simples.gpkg"


def conectar_bd():
    """Estabelece conexão com PostgreSQL"""
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        print("✓ Conexão estabelecida")
        return conn
    except psycopg2.Error as e:
        print(f"✗ Erro ao conectar: {e}")
        sys.exit(1)


def verificar_tabelas(conn):
    """Verifica tabelas necessárias"""
    print("\nVerificando tabelas...")
    cursor = conn.cursor()
    
    tabelas_obrigatorias = {
        'planet_osm_roads': 'Vias OSM',
        'municipios_sp': 'Municípios',
        'malha_rodoviaria_der_sp': 'Malha DER-SP'
    }
    
    tabelas_opcionais = {
        'areas_urbanas_sp': 'Áreas urbanas'
    }
    
    todas_ok = True
    tem_urbanas = False
    
    for tabela, desc in tabelas_obrigatorias.items():
        cursor.execute(f"""
            SELECT EXISTS (
                SELECT FROM information_schema.tables 
                WHERE table_name = '{tabela}'
            );
        """)
        
        if cursor.fetchone()[0]:
            cursor.execute(f"SELECT COUNT(*) FROM {tabela};")
            count = cursor.fetchone()[0]
            print(f"  ✓ {desc:20s} | {count:>10,} registros")
        else:
            print(f"  ✗ {desc:20s} | Não encontrada")
            todas_ok = False
    
    # Verificar opcionais
    for tabela, desc in tabelas_opcionais.items():
        cursor.execute(f"""
            SELECT EXISTS (
                SELECT FROM information_schema.tables 
                WHERE table_name = '{tabela}'
            );
        """)
        
        if cursor.fetchone()[0]:
            cursor.execute(f"SELECT COUNT(*) FROM {tabela};")
            count = cursor.fetchone()[0]
            print(f"  ✓ {desc:20s} | {count:>10,} registros")
            tem_urbanas = True
        else:
            print(f"  ⚠ {desc:20s} | Não encontrada (será ignorado)")
    
    cursor.close()
    
    if not todas_ok:
        print("\n⚠ Execute os scripts de importação primeiro!")
        sys.exit(1)
    
    print("✓ Tabelas obrigatórias disponíveis\n")
    return tem_urbanas


def processar_vicinais_simples(conn, tem_urbanas=False):
    """Processa vicinais pela abordagem de exclusão espacial"""
    
    print("="*70)
    print("PROCESSAMENTO SIMPLES - EXCLUSÃO POR SOBREPOSIÇÃO")
    print("="*70)
    print("\n📋 CRITÉRIOS:")
    print(f"  ✓ Incluir: TODAS as vias OSM (exceto as excluídas abaixo)")
    print(f"  ✗ Excluir: Sobreposição com DER-SP (buffer {BUFFER_DER_METROS}m)")
    if tem_urbanas:
        print(f"  ✗ Excluir: Vias em áreas urbanas")
    else:
        print(f"  ⚠ Áreas urbanas não disponíveis (não será aplicado)")
    print(f"  📏 Comprimento mínimo: {COMPRIMENTO_MINIMO}m")
    print()
    
    cursor = conn.cursor()
    
    try:
        # Passo 1: Criar buffer DER-SP se não existir
        print("Passo 1/4: Criando buffer DER-SP...")
        cursor.execute("DROP TABLE IF EXISTS buffer_der_temp;")
        
        cursor.execute(f"""
            CREATE TABLE buffer_der_temp AS
            SELECT 
                gid,
                ST_Buffer(geometry, 0.0005) as geometry  -- ~50m em graus
            FROM malha_rodoviaria_der_sp;
            
            CREATE INDEX idx_buffer_der_temp_geom 
            ON buffer_der_temp USING GIST(geometry);
        """)
        conn.commit()
        
        cursor.execute("SELECT COUNT(*) FROM buffer_der_temp;")
        count_buffer = cursor.fetchone()[0]
        print(f"  ✓ Buffer criado: {count_buffer:,} rodovias\n")
        
        # Passo 2: Processar vicinais
        print("Passo 2/4: Identificando vicinais (pode demorar alguns minutos)...")
        start_time = time.time()
        
        cursor.execute("DROP TABLE IF EXISTS vicinais_simples;")
        
        sql = f"""
        CREATE TABLE vicinais_simples AS
        WITH
        -- Todas as vias OSM (sem filtro de tipo)
        vias_todas AS (
            SELECT 
                osm_id,
                name,
                ref,
                highway,
                surface,
                service,
                oneway,
                lanes,
                maxspeed,
                way as geometry,
                ST_Length(way) * 111000 as comprimento_m  -- Aproximação em metros
            FROM planet_osm_roads
            WHERE ST_Length(way) * 111000 >= {COMPRIMENTO_MINIMO}
        ),
        
        -- Excluir sobreposições com DER-SP
        vias_fora_der AS (
            SELECT v.*
            FROM vias_todas v
            WHERE NOT EXISTS (
                SELECT 1 
                FROM buffer_der_temp b 
                WHERE ST_Intersects(v.geometry, b.geometry)
            )
        ),
        
        -- Excluir vias em áreas urbanas (se disponível)
        vias_rurais AS (
            SELECT v.*
            FROM vias_fora_der v
            {f"WHERE NOT EXISTS (SELECT 1 FROM areas_urbanas_sp u WHERE ST_Intersects(v.geometry, u.geometry))" if tem_urbanas else ""}
        ),
        
        -- Associar município
        vicinais_finais AS (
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
                v.comprimento_m,
                v.geometry,
                m."CD_MUN" as codigo_ibge,
                m."NM_MUN" as municipio,
                'simples_v1' as metodo
            FROM vias_rurais v
            LEFT JOIN municipios_sp m
                ON ST_Intersects(v.geometry, m.geometry)
        )
        
        SELECT * FROM vicinais_finais;
        """
        
        cursor.execute(sql)
        
        # Criar índices
        cursor.execute("""
            CREATE INDEX idx_vicinais_simples_geom 
            ON vicinais_simples USING GIST(geometry);
            
            CREATE INDEX idx_vicinais_simples_municipio 
            ON vicinais_simples(codigo_ibge);
            
            CREATE INDEX idx_vicinais_simples_tipo 
            ON vicinais_simples(tipo_osm);
        """)
        
        conn.commit()
        
        elapsed = time.time() - start_time
        print(f"  ✓ Processamento concluído em {elapsed:.1f}s\n")
        
        # Passo 3: Estatísticas
        print("Passo 3/4: Calculando estatísticas...")
        
        cursor.execute("SELECT COUNT(*) FROM vicinais_simples;")
        total_segmentos = cursor.fetchone()[0]
        
        cursor.execute("""
            SELECT SUM(comprimento_m) / 1000 
            FROM vicinais_simples;
        """)
        total_km = cursor.fetchone()[0] or 0
        
        cursor.execute("""
            SELECT COUNT(DISTINCT codigo_ibge) 
            FROM vicinais_simples 
            WHERE codigo_ibge IS NOT NULL;
        """)
        total_municipios = cursor.fetchone()[0]
        
        cursor.execute("""
            SELECT tipo_osm, COUNT(*), 
                   ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1) as pct
            FROM vicinais_simples
            GROUP BY tipo_osm
            ORDER BY COUNT(*) DESC
            LIMIT 10;
        """)
        dist_tipos = cursor.fetchall()
        
        print("\n" + "="*70)
        print("✓ RESULTADOS")
        print("="*70)
        print(f"  Segmentos identificados: {total_segmentos:>15,}")
        print(f"  Extensão total:          {total_km:>15,.2f} km")
        print(f"  Municípios cobertos:     {total_municipios:>15,} / 645")
        print(f"  Cobertura:               {(total_municipios/645)*100:>15,.1f}%")
        
        print("\n📊 Distribuição por tipo OSM (top 10):")
        print("-"*70)
        for tipo, count, pct in dist_tipos:
            tipo_str = tipo if tipo else '(sem tag)'
            print(f"  {tipo_str:20s} {count:>10,} ({pct:>5.1f}%)")
        
        # Limpar tabela temporária
        cursor.execute("DROP TABLE IF EXISTS buffer_der_temp;")
        conn.commit()
        
        cursor.close()
        return True
        
    except psycopg2.Error as e:
        print(f"\n✗ Erro no processamento: {e}")
        conn.rollback()
        cursor.close()
        return False


def exportar_geopackage(conn):
    """Exporta resultado para GeoPackage"""
    
    print(f"\nPasso 4/4: Exportando para GeoPackage...")
    print(f"  Arquivo: {OUTPUT_GPKG.name}")
    
    try:
        # Criar diretório se não existir
        OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
        
        # Ler dados do PostgreSQL
        engine = create_engine(DB_CONNECTION_STRING)
        
        print("  Lendo dados do banco...")
        gdf = gpd.read_postgis(
            "SELECT * FROM vicinais_simples",
            engine,
            geom_col='geometry'
        )
        
        print(f"  Registros lidos: {len(gdf):,}")
        
        # Salvar GeoPackage
        print("  Salvando arquivo...")
        gdf.to_file(OUTPUT_GPKG, driver='GPKG', layer='vicinais_simples')
        
        # Tamanho do arquivo
        file_size = OUTPUT_GPKG.stat().st_size / (1024*1024)
        
        print(f"\n✓ Arquivo criado com sucesso!")
        print(f"  Local: {OUTPUT_GPKG}")
        print(f"  Tamanho: {file_size:.1f} MB")
        print(f"  Camada: vicinais_simples")
        
        return True
        
    except Exception as e:
        print(f"\n✗ Erro ao exportar: {e}")
        return False


def main():
    """Função principal"""
    
    print("\n" + "="*70)
    print("PROCESSAMENTO SIMPLES DE ESTRADAS VICINAIS")
    print("Abordagem: Exclusão por Sobreposição Espacial")
    print("="*70 + "\n")
    
    # Conectar
    conn = conectar_bd()
    
    # Verificar tabelas
    tem_urbanas = verificar_tabelas(conn)
    
    # Processar
    if not processar_vicinais_simples(conn, tem_urbanas):
        conn.close()
        sys.exit(1)
    
    # Exportar
    if not exportar_geopackage(conn):
        conn.close()
        sys.exit(1)
    
    # Fechar
    conn.close()
    
    print("\n" + "="*70)
    print("✓ PROCESSAMENTO CONCLUÍDO!")
    print("="*70)
    print(f"\n📁 Arquivo gerado: {OUTPUT_GPKG}")
    print("\n💡 Para visualizar:")
    print("   - Abrir no QGIS")
    print("   - Ou instalar extensão GIS no VS Code")


if __name__ == "__main__":
    main()
