#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script: Criar Schema e Habilitar PostGIS
Projeto: Identificação de Estradas Vicinais Municipais - São Paulo

Este script:
1. Cria schema específico 'estradas_vicinais'
2. Habilita extensão PostGIS
3. Configura permissões
4. Testa conexão

Autor: [Nome]
Data: 25/11/2025
"""

import sys
from pathlib import Path
import psycopg2
from psycopg2 import sql

# Importar configurações
sys.path.append(str(Path(__file__).parent))
from config import DB_CONFIG, DB_SCHEMA


def conectar_bd():
    """Estabelece conexão com PostgreSQL"""
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        print("✓ Conexão com banco de dados estabelecida")
        print(f"  Host: {DB_CONFIG['host']}")
        print(f"  Port: {DB_CONFIG['port']}")
        print(f"  Database: {DB_CONFIG['database']}")
        print(f"  User: {DB_CONFIG['user']}")
        return conn
    except psycopg2.Error as e:
        print(f"✗ Erro ao conectar ao banco: {e}")
        sys.exit(1)


def verificar_postgis(conn):
    """Verifica se PostGIS está instalado"""
    
    print("\nVerificando PostGIS...")
    cursor = conn.cursor()
    
    try:
        # Verificar se extensão existe
        cursor.execute("""
            SELECT EXISTS(
                SELECT 1 FROM pg_extension WHERE extname = 'postgis'
            );
        """)
        
        existe = cursor.fetchone()[0]
        
        if existe:
            # Obter versão
            cursor.execute("SELECT PostGIS_Version();")
            versao = cursor.fetchone()[0]
            print(f"✓ PostGIS instalado: {versao}")
            return True
        else:
            print("⚠ PostGIS não está instalado")
            return False
            
    except psycopg2.Error as e:
        print(f"⚠ Erro ao verificar PostGIS: {e}")
        return False
    finally:
        cursor.close()


def criar_extensao_postgis(conn):
    """Cria extensão PostGIS se não existir"""
    
    print("\nCriando extensão PostGIS...")
    cursor = conn.cursor()
    
    try:
        cursor.execute("CREATE EXTENSION IF NOT EXISTS postgis;")
        cursor.execute("CREATE EXTENSION IF NOT EXISTS postgis_topology;")
        conn.commit()
        
        # Verificar versão
        cursor.execute("SELECT PostGIS_Version();")
        versao = cursor.fetchone()[0]
        print(f"✓ PostGIS habilitado: {versao}")
        
    except psycopg2.Error as e:
        print(f"✗ Erro ao criar extensão PostGIS: {e}")
        print("\nSoluções:")
        print("  1. Instalar PostGIS no servidor")
        print("  2. Ter permissões de superusuário")
        print("  3. Pedir ao DBA para habilitar PostGIS")
        conn.rollback()
        return False
    finally:
        cursor.close()
    
    return True


def criar_schema(conn):
    """Cria schema específico para o projeto"""
    
    print(f"\nCriando schema '{DB_SCHEMA}'...")
    cursor = conn.cursor()
    
    try:
        # Criar schema
        cursor.execute(sql.SQL(
            "CREATE SCHEMA IF NOT EXISTS {}"
        ).format(sql.Identifier(DB_SCHEMA)))
        
        # Configurar search_path
        cursor.execute(sql.SQL(
            "ALTER DATABASE {} SET search_path TO {}, public;"
        ).format(
            sql.Identifier(DB_CONFIG['database']),
            sql.Identifier(DB_SCHEMA)
        ))
        
        # Dar permissões ao usuário
        cursor.execute(sql.SQL(
            "GRANT ALL ON SCHEMA {} TO {};"
        ).format(
            sql.Identifier(DB_SCHEMA),
            sql.Identifier(DB_CONFIG['user'])
        ))
        
        conn.commit()
        print(f"✓ Schema '{DB_SCHEMA}' criado com sucesso")
        
        return True
        
    except psycopg2.Error as e:
        print(f"✗ Erro ao criar schema: {e}")
        conn.rollback()
        return False
    finally:
        cursor.close()


def verificar_schema(conn):
    """Verifica se schema existe"""
    
    cursor = conn.cursor()
    
    try:
        cursor.execute("""
            SELECT EXISTS(
                SELECT 1 FROM pg_namespace WHERE nspname = %s
            );
        """, (DB_SCHEMA,))
        
        existe = cursor.fetchone()[0]
        
        if existe:
            print(f"✓ Schema '{DB_SCHEMA}' está disponível")
        else:
            print(f"⚠ Schema '{DB_SCHEMA}' não encontrado")
        
        return existe
        
    except psycopg2.Error as e:
        print(f"✗ Erro ao verificar schema: {e}")
        return False
    finally:
        cursor.close()


def testar_criacao_tabela(conn):
    """Testa criação de tabela com geometria"""
    
    print("\nTestando criação de tabela com geometria...")
    cursor = conn.cursor()
    
    try:
        # Criar tabela de teste no schema
        cursor.execute(sql.SQL("""
            DROP TABLE IF EXISTS {}.teste_geometria;
            CREATE TABLE {}.teste_geometria (
                id SERIAL PRIMARY KEY,
                nome VARCHAR(100),
                geom GEOMETRY(Point, 31983)
            );
        """).format(
            sql.Identifier(DB_SCHEMA),
            sql.Identifier(DB_SCHEMA)
        ))
        
        # Inserir ponto de teste (São Paulo)
        cursor.execute(sql.SQL("""
            INSERT INTO {}.teste_geometria (nome, geom)
            VALUES ('São Paulo', ST_SetSRID(ST_MakePoint(323000, 7395000), 31983));
        """).format(sql.Identifier(DB_SCHEMA)))
        
        # Consultar
        cursor.execute(sql.SQL("""
            SELECT nome, ST_AsText(geom)
            FROM {}.teste_geometria;
        """).format(sql.Identifier(DB_SCHEMA)))
        
        result = cursor.fetchone()
        
        # Dropar tabela de teste
        cursor.execute(sql.SQL("""
            DROP TABLE {}.teste_geometria;
        """).format(sql.Identifier(DB_SCHEMA)))
        
        conn.commit()
        
        print(f"✓ Teste bem-sucedido: {result[0]} - {result[1]}")
        return True
        
    except psycopg2.Error as e:
        print(f"✗ Erro no teste: {e}")
        conn.rollback()
        return False
    finally:
        cursor.close()


def listar_tabelas_schema(conn):
    """Lista tabelas existentes no schema"""
    
    cursor = conn.cursor()
    
    try:
        cursor.execute("""
            SELECT table_name 
            FROM information_schema.tables 
            WHERE table_schema = %s
            ORDER BY table_name;
        """, (DB_SCHEMA,))
        
        tabelas = cursor.fetchall()
        
        if tabelas:
            print(f"\nTabelas existentes no schema '{DB_SCHEMA}':")
            for (tabela,) in tabelas:
                print(f"  - {tabela}")
        else:
            print(f"\nNenhuma tabela encontrada no schema '{DB_SCHEMA}' (schema vazio)")
        
    except psycopg2.Error as e:
        print(f"✗ Erro ao listar tabelas: {e}")
    finally:
        cursor.close()


def main():
    """Função principal"""
    
    print("="*70)
    print("CONFIGURAÇÃO POSTGRESQL/POSTGIS")
    print("Projeto: Estradas Vicinais Municipais - São Paulo")
    print("="*70)
    
    # Conectar
    conn = conectar_bd()
    
    # Verificar PostGIS
    if not verificar_postgis(conn):
        print("\nTentando criar extensão PostGIS...")
        if not criar_extensao_postgis(conn):
            print("\n⚠ PostGIS não pôde ser habilitado")
            print("  Solicite ao DBA ou instale PostGIS")
    
    # Criar schema
    if not verificar_schema(conn):
        criar_schema(conn)
    else:
        print(f"\nSchema '{DB_SCHEMA}' já existe")
    
    # Testar criação de tabela
    testar_criacao_tabela(conn)
    
    # Listar tabelas
    listar_tabelas_schema(conn)
    
    print("\n" + "="*70)
    print("✓ CONFIGURAÇÃO CONCLUÍDA!")
    print("="*70)
    print(f"\nSchema: {DB_SCHEMA}")
    print("\nPróximos passos:")
    print("  1. Importar OSM: osm2pgsql com opção -S (schema)")
    print("  2. Importar IBGE: python scripts/02_importar_postgresql.py")
    print("  3. Processar: python scripts/03_processar_vicinais.py")
    
    # Fechar conexão
    conn.close()


if __name__ == "__main__":
    main()
