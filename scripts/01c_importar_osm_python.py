#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script: Importar OSM PBF para PostgreSQL (via Python)
Projeto: Identificação de Estradas Vicinais Municipais - São Paulo

Este script importa dados OSM diretamente para PostgreSQL usando Python
(alternativa ao osm2pgsql quando não disponível)

Autor: [Nome]
Data: 25/11/2025
"""

import sys
import osmium
from pathlib import Path
import psycopg2
from psycopg2 import sql
from tqdm import tqdm
import time

# Importar configurações
sys.path.append(str(Path(__file__).parent))
from config import DB_CONFIG, DB_SCHEMA

# Arquivo OSM
OSM_FILE = Path(__file__).parent.parent / "dados" / "osm" / "sudeste-latest.osm.pbf"


class RoadHandler(osmium.SimpleHandler):
    """Handler para processar apenas estradas do OSM"""
    
    def __init__(self):
        super().__init__()
        self.roads = []
        self.count = 0
        self.batch_size = 5000
        
    def way(self, w):
        """Processa ways (linhas)"""
        
        # Filtrar apenas vias com tag highway
        if 'highway' not in w.tags:
            return
        
        # Pular se não tem geometria válida
        if len(w.nodes) < 2:
            return
        
        # Extrair tags importantes
        tags = {
            'osm_id': w.id,
            'highway': w.tags.get('highway', ''),
            'name': w.tags.get('name', ''),
            'ref': w.tags.get('ref', ''),
            'surface': w.tags.get('surface', ''),
            'service': w.tags.get('service', ''),
            'lanes': w.tags.get('lanes', ''),
            'maxspeed': w.tags.get('maxspeed', ''),
            'oneway': w.tags.get('oneway', ''),
        }
        
        # Extrair coordenadas dos nós
        try:
            coords = [(n.lon, n.lat) for n in w.nodes]
            if len(coords) >= 2:
                tags['coords'] = coords
                self.roads.append(tags)
                self.count += 1
        except Exception as e:
            pass


def conectar_bd():
    """Conecta ao PostgreSQL"""
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        print(f"✓ Conectado: {DB_CONFIG['database']}")
        return conn
    except Exception as e:
        print(f"✗ Erro: {e}")
        sys.exit(1)


def criar_tabela(conn):
    """Cria tabela para armazenar vias OSM"""
    
    print(f"\nCriando tabela no schema '{DB_SCHEMA}'...")
    
    cursor = conn.cursor()
    
    try:
        # Dropar se existir
        cursor.execute(sql.SQL(
            "DROP TABLE IF EXISTS {}.planet_osm_roads CASCADE;"
        ).format(sql.Identifier(DB_SCHEMA)))
        
        # Criar tabela
        cursor.execute(sql.SQL("""
            CREATE TABLE {}.planet_osm_roads (
                id SERIAL PRIMARY KEY,
                osm_id BIGINT,
                highway VARCHAR(100),
                name TEXT,
                ref VARCHAR(100),
                surface VARCHAR(100),
                service VARCHAR(100),
                lanes VARCHAR(50),
                maxspeed VARCHAR(50),
                oneway VARCHAR(50),
                way GEOMETRY(LineString, 4326)
            );
        """).format(sql.Identifier(DB_SCHEMA)))
        
        # Criar índices
        cursor.execute(sql.SQL("""
            CREATE INDEX idx_roads_way ON {}.planet_osm_roads USING GIST(way);
        """).format(sql.Identifier(DB_SCHEMA)))
        
        cursor.execute(sql.SQL("""
            CREATE INDEX idx_roads_highway ON {}.planet_osm_roads(highway);
        """).format(sql.Identifier(DB_SCHEMA)))
        
        cursor.execute(sql.SQL("""
            CREATE INDEX idx_roads_osm_id ON {}.planet_osm_roads(osm_id);
        """).format(sql.Identifier(DB_SCHEMA)))
        
        conn.commit()
        print("✓ Tabela criada com índices")
        
    except Exception as e:
        print(f"✗ Erro ao criar tabela: {e}")
        conn.rollback()
        raise
    
    finally:
        cursor.close()


def inserir_roads_batch(conn, roads_batch):
    """Insere batch de estradas no banco"""
    
    cursor = conn.cursor()
    
    try:
        for road in roads_batch:
            coords = road.pop('coords')
            
            # Criar WKT LineString
            coords_str = ','.join([f"{lon} {lat}" for lon, lat in coords])
            wkt = f"LINESTRING({coords_str})"
            
            cursor.execute(sql.SQL("""
                INSERT INTO {}.planet_osm_roads 
                (osm_id, highway, name, ref, surface, service, lanes, maxspeed, oneway, way)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, ST_GeomFromText(%s, 4326))
            """).format(sql.Identifier(DB_SCHEMA)), (
                road['osm_id'],
                road['highway'],
                road['name'] or None,
                road['ref'] or None,
                road['surface'] or None,
                road['service'] or None,
                road['lanes'] or None,
                road['maxspeed'] or None,
                road['oneway'] or None,
                wkt
            ))
        
        conn.commit()
        
    except Exception as e:
        print(f"\n✗ Erro ao inserir batch: {e}")
        conn.rollback()
        raise
    
    finally:
        cursor.close()


def processar_osm():
    """Processa arquivo OSM PBF"""
    
    print("="*70)
    print("IMPORTAÇÃO OSM → POSTGRESQL (PYTHON)")
    print("="*70)
    
    # Verificar arquivo
    if not OSM_FILE.exists():
        print(f"✗ Arquivo não encontrado: {OSM_FILE}")
        sys.exit(1)
    
    file_size = OSM_FILE.stat().st_size / (1024*1024)
    print(f"\n✓ Arquivo: {OSM_FILE.name}")
    print(f"  Tamanho: {file_size:.2f} MB")
    
    # Conectar banco
    conn = conectar_bd()
    
    # Criar tabela
    criar_tabela(conn)
    
    # Primeira passagem: contar vias
    print("\nContando vias com tag highway...")
    handler_count = RoadHandler()
    try:
        handler_count.apply_file(str(OSM_FILE), locations=True)
        total_roads = handler_count.count
        print(f"✓ Total de vias encontradas: {total_roads:,}")
    except Exception as e:
        print(f"✗ Erro ao ler arquivo: {e}")
        conn.close()
        sys.exit(1)
    
    # Segunda passagem: importar vias
    print(f"\nImportando vias para PostgreSQL...")
    print(f"Schema: {DB_SCHEMA}")
    print(f"Tabela: planet_osm_roads")
    print()
    
    handler = RoadHandler()
    handler.batch_size = 5000
    inserted = 0
    
    try:
        with tqdm(total=total_roads, desc="Importando", unit=" vias") as pbar:
            handler.apply_file(str(OSM_FILE), locations=True)
            
            # Processar em batches
            while handler.roads:
                batch = handler.roads[:handler.batch_size]
                handler.roads = handler.roads[handler.batch_size:]
                
                inserir_roads_batch(conn, batch)
                inserted += len(batch)
                pbar.update(len(batch))
                
                # Re-aplicar para pegar mais dados
                if not handler.roads and inserted < total_roads:
                    handler.apply_file(str(OSM_FILE), locations=True)
    
    except KeyboardInterrupt:
        print("\n⚠ Importação interrompida pelo usuário")
        conn.close()
        sys.exit(1)
    
    except Exception as e:
        print(f"\n✗ Erro na importação: {e}")
        conn.close()
        sys.exit(1)
    
    # Estatísticas finais
    cursor = conn.cursor()
    cursor.execute(sql.SQL(
        "SELECT COUNT(*) FROM {}.planet_osm_roads;"
    ).format(sql.Identifier(DB_SCHEMA)))
    total_inserted = cursor.fetchone()[0]
    cursor.close()
    
    print("\n" + "="*70)
    print("✓ IMPORTAÇÃO CONCLUÍDA!")
    print("="*70)
    print(f"\nVias importadas: {total_inserted:,}")
    print(f"Schema: {DB_SCHEMA}")
    print(f"Tabela: planet_osm_roads")
    
    # Estatísticas por tipo
    print("\nDistribuição por tipo de via:")
    cursor = conn.cursor()
    cursor.execute(sql.SQL("""
        SELECT highway, COUNT(*) as total
        FROM {}.planet_osm_roads
        GROUP BY highway
        ORDER BY total DESC
        LIMIT 15;
    """).format(sql.Identifier(DB_SCHEMA)))
    
    for row in cursor.fetchall():
        print(f"  {row[0]:20s}: {row[1]:>10,}")
    
    cursor.close()
    conn.close()
    
    print("\nPróximo passo:")
    print("  python scripts/02_importar_postgresql.py")


if __name__ == "__main__":
    processar_osm()
