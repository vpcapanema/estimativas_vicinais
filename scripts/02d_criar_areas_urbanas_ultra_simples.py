#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script 02d: Criar Áreas Urbanas - Abordagem Ultra Simplificada
Projeto: Identificação de Estradas Vicinais Municipais - São Paulo

Abordagem simplificada:
- Apenas marca as vias residential/living_street como "urbanas"
- Não cria polígonos, apenas usa as linhas para teste de interseção

Autor: Sistema
Data: 11/01/2026
"""

import sys
from pathlib import Path
import psycopg2

sys.path.append(str(Path(__file__).parent))
from config import DB_CONFIG


def conectar_bd():
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        print("✓ Conexão estabelecida")
        return conn
    except psycopg2.Error as e:
        print(f"✗ Erro: {e}")
        sys.exit(1)


def criar_areas_urbanas():
    conn = conectar_bd()
    cursor = conn.cursor()
    
    print("\n" + "="*70)
    print("CRIANDO ÁREAS URBANAS SIMPLIFICADAS")
    print("="*70)
    print("\nUsando apenas vias residential/living_street como proxy")
    print()
    
    try:
        print("Criando tabela areas_urbanas_sp...")
        
        cursor.execute("DROP TABLE IF EXISTS areas_urbanas_sp;")
        
        # Criar tabela simples apenas com vias residenciais
        cursor.execute("""
            CREATE TABLE areas_urbanas_sp AS
            SELECT 
                osm_id as gid,
                way as geometry
            FROM planet_osm_roads
            WHERE highway IN ('residential', 'living_street');
            
            CREATE INDEX idx_areas_urbanas_sp_geom 
            ON areas_urbanas_sp USING GIST(geometry);
        """)
        
        conn.commit()
        
        cursor.execute("SELECT COUNT(*) FROM areas_urbanas_sp;")
        count = cursor.fetchone()[0]
        
        print(f"\n✓ Tabela criada com sucesso!")
        print(f"  Registros: {count:,} vias urbanas")
        print(f"  Tabela: areas_urbanas_sp")
        
        cursor.close()
        conn.close()
        
        print("\n💡 Próximo passo:")
        print("   python scripts/04_processar_vicinais_simples.py")
        
    except psycopg2.Error as e:
        print(f"\n✗ Erro: {e}")
        conn.rollback()
        cursor.close()
        conn.close()
        sys.exit(1)


if __name__ == "__main__":
    criar_areas_urbanas()
