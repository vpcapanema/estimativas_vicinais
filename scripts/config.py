#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Configurações do Projeto
Projeto: Identificação de Estradas Vicinais Municipais - São Paulo

Autor: [Nome]
Data: 25/11/2025
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Carregar variáveis de ambiente
load_dotenv()

# =============================================================================
# DIRETÓRIOS DO PROJETO
# =============================================================================

BASE_DIR = Path(__file__).parent.parent
DADOS_DIR = BASE_DIR / "dados"
SCRIPTS_DIR = BASE_DIR / "scripts"
RESULTADOS_DIR = BASE_DIR / "resultados"
ARTIGO_DIR = BASE_DIR / "artigo"

# Subdiretórios de dados
OSM_DIR = DADOS_DIR / "osm"
IBGE_DIR = DADOS_DIR / "ibge"
AREAS_URBANAS_DIR = DADOS_DIR / "areas_urbanas"

# Subdiretórios de resultados
MAPAS_DIR = RESULTADOS_DIR / "mapas"
ESTATISTICAS_DIR = RESULTADOS_DIR / "estatisticas"

# Subdiretórios do artigo
FIGURAS_DIR = ARTIGO_DIR / "figuras"
TABELAS_DIR = ARTIGO_DIR / "tabelas"

# =============================================================================
# CONFIGURAÇÕES DO BANCO DE DADOS POSTGRESQL
# =============================================================================

DB_CONFIG = {
    'host': os.getenv('DB_HOST', 'localhost'),
    'port': os.getenv('DB_PORT', '5432'),
    'database': os.getenv('DB_NAME', 'estradas_vicinais'),
    'user': os.getenv('DB_USER', 'postgres'),
    'password': os.getenv('DB_PASSWORD', 'postgres')
}

# Schema específico do projeto
DB_SCHEMA = os.getenv('DB_SCHEMA', 'estradas_vicinais')

# String de conexão SQLAlchemy
DB_CONNECTION_STRING = (
    f"postgresql://{DB_CONFIG['user']}:{DB_CONFIG['password']}"
    f"@{DB_CONFIG['host']}:{DB_CONFIG['port']}/{DB_CONFIG['database']}"
)

# String de conexão com schema
DB_CONNECTION_STRING_WITH_SCHEMA = (
    f"postgresql://{DB_CONFIG['user']}:{DB_CONFIG['password']}"
    f"@{DB_CONFIG['host']}:{DB_CONFIG['port']}/{DB_CONFIG['database']}"
    f"?options=-c%20search_path={DB_SCHEMA},public"
)

# =============================================================================
# SISTEMA DE REFERÊNCIA DE COORDENADAS
# =============================================================================

# SIRGAS 2000 / UTM zone 23S (São Paulo)
EPSG_TARGET = 31983

# WGS 84 (usado pelo OSM)
EPSG_WGS84 = 4326

# =============================================================================
# PARÂMETROS DA METODOLOGIA
# =============================================================================

# Tipos de via (highway) a INCLUIR como candidatas a vicinais
HIGHWAY_INCLUIR = [
    'tertiary',
    'unclassified',
    'residential',
    'service',
    'track'
]

# Tipos de via (highway) a EXCLUIR (rodovias principais)
HIGHWAY_EXCLUIR = [
    'motorway',
    'trunk',
    'primary',
    'secondary'
]

# Tipos de serviço (service) a EXCLUIR (vias internas)
SERVICE_EXCLUIR = [
    'parking_aisle',
    'driveway',
    'alley'
]

# Prefixos de referência a EXCLUIR (rodovias numeradas)
REF_EXCLUIR_PREFIXOS = [
    'BR-',
    'SP-'
]

# Comprimento mínimo de segmento (metros)
COMPRIMENTO_MINIMO = 200

# =============================================================================
# CONFIGURAÇÕES DE VISUALIZAÇÃO
# =============================================================================

# Cores para mapas
CORES_MAPA = {
    'vicinal': '#FF6B6B',
    'municipio': '#4ECDC4',
    'urbano': '#FFE66D',
    'fundo': '#F7F7F7'
}

# DPI para figuras
DPI_FIGURAS = 300

# Tamanho padrão de figuras (polegadas)
TAMANHO_FIGURA = (12, 8)

# =============================================================================
# NOMES DE TABELAS NO BANCO DE DADOS
# =============================================================================

TABELAS = {
    'osm_roads': 'planet_osm_roads',
    'municipios': 'municipios_sp',
    'areas_urbanas': 'areas_urbanas_sp',
    'vicinais': 'estradas_vicinais_municipais_sp',
    'estatisticas_mun': 'estatisticas_municipios'
}

# =============================================================================
# VALIDAÇÃO
# =============================================================================

# Número de municípios para validação amostral
N_MUNICIPIOS_VALIDACAO = 30

# Seed para reprodutibilidade
RANDOM_SEED = 42

# =============================================================================
# FUNÇÕES AUXILIARES
# =============================================================================

def criar_diretorios():
    """Cria todos os diretórios necessários do projeto"""
    diretorios = [
        DADOS_DIR, OSM_DIR, IBGE_DIR, AREAS_URBANAS_DIR,
        SCRIPTS_DIR, RESULTADOS_DIR, MAPAS_DIR, ESTATISTICAS_DIR,
        ARTIGO_DIR, FIGURAS_DIR, TABELAS_DIR
    ]
    
    for diretorio in diretorios:
        diretorio.mkdir(parents=True, exist_ok=True)
    
    print("✓ Diretórios criados com sucesso")


def verificar_arquivos_dados():
    """Verifica se os arquivos de dados necessários existem"""
    arquivos_necessarios = {
        'OSM Brasil': OSM_DIR / 'brazil-latest.osm.pbf',
        'Municípios SP': IBGE_DIR / 'SP_Municipios_2022.zip',
        'Setores Censitários': IBGE_DIR / 'sp_setores_censitarios.zip'
    }
    
    print("\nVerificando arquivos de dados:")
    print("-" * 50)
    
    todos_presentes = True
    for nome, caminho in arquivos_necessarios.items():
        existe = caminho.exists()
        status = "✓" if existe else "✗"
        print(f"{status} {nome}: {caminho}")
        if not existe:
            todos_presentes = False
    
    print("-" * 50)
    
    if not todos_presentes:
        print("\n⚠️  Alguns arquivos estão faltando.")
        print("Execute: python scripts/01_download_dados.py")
        return False
    else:
        print("\n✓ Todos os arquivos necessários estão presentes")
        return True


if __name__ == "__main__":
    print("Configurações do Projeto - Estradas Vicinais SP")
    print("=" * 70)
    print(f"Diretório base: {BASE_DIR}")
    print(f"EPSG target: {EPSG_TARGET}")
    print(f"Banco de dados: {DB_CONFIG['database']}")
    print("=" * 70)
    
    criar_diretorios()
    verificar_arquivos_dados()
