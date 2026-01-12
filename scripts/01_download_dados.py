#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script 01: Download de Dados
Projeto: Identificação de Estradas Vicinais Municipais - São Paulo

Este script automatiza o download dos dados necessários:
- OpenStreetMap (Geofabrik)
- Limites Municipais (IBGE)
- Setores Censitários (IBGE)

Autor: [Nome]
Data: 25/11/2025
"""

import os
import sys
import requests
from pathlib import Path
from tqdm import tqdm
from urllib.parse import urlparse

# Configuração de diretórios
BASE_DIR = Path(__file__).parent.parent
DADOS_DIR = BASE_DIR / "dados"
OSM_DIR = DADOS_DIR / "osm"
IBGE_DIR = DADOS_DIR / "ibge"

# URLs dos dados
URLS = {
    'osm_brazil': 'https://download.geofabrik.de/south-america/brazil-latest.osm.pbf',
    'municipios_sp': 'https://geoftp.ibge.gov.br/organizacao_do_territorio/malhas_territoriais/malhas_municipais/municipio_2022/UFs/SP/SP_Municipios_2022.zip',
    'setores_censo': 'https://geoftp.ibge.gov.br/recortes_para_fins_estatisticos/malha_de_setores_censitarios/censo_2010/base_de_faces_de_logradouros_versao_2019/SP/sp_setores_censitarios.zip'
}


def download_file(url: str, destination: Path, description: str = "Downloading"):
    """
    Faz download de arquivo com barra de progresso.
    
    Args:
        url: URL do arquivo
        destination: Caminho de destino
        description: Descrição para a barra de progresso
    """
    # Criar diretório se não existir
    destination.parent.mkdir(parents=True, exist_ok=True)
    
    # Verificar se arquivo já existe
    if destination.exists():
        print(f"✓ Arquivo já existe: {destination.name}")
        return
    
    print(f"Baixando: {description}")
    print(f"URL: {url}")
    
    try:
        # Fazer requisição
        response = requests.get(url, stream=True)
        response.raise_for_status()
        
        # Obter tamanho total
        total_size = int(response.headers.get('content-length', 0))
        
        # Download com barra de progresso
        with open(destination, 'wb') as file, tqdm(
            desc=destination.name,
            total=total_size,
            unit='iB',
            unit_scale=True,
            unit_divisor=1024,
        ) as pbar:
            for data in response.iter_content(chunk_size=1024):
                size = file.write(data)
                pbar.update(size)
        
        print(f"✓ Download concluído: {destination.name}\n")
        
    except requests.exceptions.RequestException as e:
        print(f"✗ Erro ao baixar {url}: {e}")
        if destination.exists():
            destination.unlink()
        sys.exit(1)


def extrair_zip(zip_path: Path):
    """
    Extrai arquivo ZIP.
    
    Args:
        zip_path: Caminho do arquivo ZIP
    """
    import zipfile
    
    extract_dir = zip_path.parent
    
    print(f"Extraindo: {zip_path.name}")
    
    try:
        with zipfile.ZipFile(zip_path, 'r') as zip_ref:
            zip_ref.extractall(extract_dir)
        print(f"✓ Extração concluída\n")
        
    except zipfile.BadZipFile as e:
        print(f"✗ Erro ao extrair {zip_path}: {e}")
        sys.exit(1)


def main():
    """Função principal"""
    
    print("="*70)
    print("DOWNLOAD DE DADOS - ESTRADAS VICINAIS MUNICIPAIS SP")
    print("="*70)
    print()
    
    # 1. Download OSM Brasil
    print("1. OpenStreetMap Brasil")
    print("-" * 70)
    osm_file = OSM_DIR / "brazil-latest.osm.pbf"
    download_file(URLS['osm_brazil'], osm_file, "OSM Brasil (PBF)")
    
    # 2. Download Municípios SP
    print("2. Limites Municipais - São Paulo")
    print("-" * 70)
    municipios_zip = IBGE_DIR / "SP_Municipios_2022.zip"
    download_file(URLS['municipios_sp'], municipios_zip, "Municípios SP 2022")
    
    if municipios_zip.exists():
        extrair_zip(municipios_zip)
    
    # 3. Download Setores Censitários
    print("3. Setores Censitários - São Paulo")
    print("-" * 70)
    setores_zip = IBGE_DIR / "sp_setores_censitarios.zip"
    download_file(URLS['setores_censo'], setores_zip, "Setores Censitários SP")
    
    if setores_zip.exists():
        extrair_zip(setores_zip)
    
    # Resumo final
    print("="*70)
    print("RESUMO DO DOWNLOAD")
    print("="*70)
    print(f"OSM Brasil: {osm_file.exists() and '✓' or '✗'} {osm_file}")
    print(f"Municípios SP: {municipios_zip.exists() and '✓' or '✗'} {municipios_zip}")
    print(f"Setores Censitários: {setores_zip.exists() and '✓' or '✗'} {setores_zip}")
    print()
    print("✓ Download de dados concluído!")
    print()
    print("Próximo passo: executar 02_importar_postgresql.py")
    print("="*70)


if __name__ == "__main__":
    main()
