#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script 01b: Download apenas dados IBGE
Projeto: Identificação de Estradas Vicinais Municipais - São Paulo

Baixa apenas:
- Limites Municipais SP (IBGE)
- Setores Censitários SP (IBGE)

Autor: [Nome]
Data: 25/11/2025
"""

import sys
import requests
from pathlib import Path
from tqdm import tqdm
import zipfile

# Configuração de diretórios
BASE_DIR = Path(__file__).parent.parent
DADOS_DIR = BASE_DIR / "dados"
IBGE_DIR = DADOS_DIR / "ibge"

# URLs dos dados IBGE
URLS = {
    'municipios_sp': 'https://geoftp.ibge.gov.br/organizacao_do_territorio/malhas_territoriais/malhas_municipais/municipio_2022/UFs/SP/SP_Municipios_2022.zip',
    'setores_censo': 'https://geoftp.ibge.gov.br/organizacao_do_territorio/malhas_territoriais/malhas_de_setores_censitarios/censo_2010/setores_censitarios_shp/SP/sp_setores_censitarios.zip'
}


def download_file(url: str, destination: Path, description: str = "Downloading"):
    """Faz download de arquivo com barra de progresso"""
    
    destination.parent.mkdir(parents=True, exist_ok=True)
    
    if destination.exists():
        print(f"✓ Arquivo já existe: {destination.name}")
        return True
    
    print(f"\nBaixando: {description}")
    print(f"Destino: {destination.name}")
    
    try:
        response = requests.get(url, stream=True, timeout=30)
        response.raise_for_status()
        
        total_size = int(response.headers.get('content-length', 0))
        
        with open(destination, 'wb') as file, tqdm(
            desc=destination.name,
            total=total_size,
            unit='iB',
            unit_scale=True,
            unit_divisor=1024,
        ) as pbar:
            for data in response.iter_content(chunk_size=8192):
                size = file.write(data)
                pbar.update(size)
        
        print(f"✓ Download concluído!\n")
        return True
        
    except Exception as e:
        print(f"✗ Erro ao baixar: {e}")
        if destination.exists():
            destination.unlink()
        return False


def extrair_zip(zip_path: Path):
    """Extrai arquivo ZIP"""
    
    if not zip_path.exists():
        return False
    
    extract_dir = zip_path.parent
    print(f"Extraindo: {zip_path.name}...")
    
    try:
        with zipfile.ZipFile(zip_path, 'r') as zip_ref:
            zip_ref.extractall(extract_dir)
        print(f"✓ Extraído em: {extract_dir}")
        return True
    except Exception as e:
        print(f"✗ Erro ao extrair: {e}")
        return False


def main():
    """Função principal"""
    
    print("="*70)
    print("DOWNLOAD DE DADOS IBGE - ESTRADAS VICINAIS MUNICIPAIS SP")
    print("="*70)
    
    # Verificar OSM
    osm_file = DADOS_DIR / "osm" / "sudeste-latest.osm.pbf"
    if osm_file.exists():
        size_mb = osm_file.stat().st_size / (1024*1024)
        print(f"\n✓ OSM Sudeste já disponível: {size_mb:.2f} MB")
    else:
        print(f"\n⚠ OSM não encontrado em: {osm_file}")
        print("  Use o arquivo sudeste-latest.osm.pbf que você já tem")
    
    # 1. Municípios SP
    print("\n" + "="*70)
    print("1. MUNICÍPIOS DE SÃO PAULO (IBGE 2022)")
    print("="*70)
    
    municipios_file = IBGE_DIR / "SP_Municipios_2022.zip"
    if download_file(URLS['municipios_sp'], municipios_file, "Municípios SP"):
        extrair_zip(municipios_file)
    
    # 2. Setores Censitários
    print("\n" + "="*70)
    print("2. SETORES CENSITÁRIOS SP (IBGE 2010/2019)")
    print("="*70)
    
    setores_file = IBGE_DIR / "sp_setores_censitarios.zip"
    if download_file(URLS['setores_censo'], setores_file, "Setores Censitários SP"):
        extrair_zip(setores_file)
    
    # Resumo
    print("\n" + "="*70)
    print("✓ DOWNLOAD CONCLUÍDO!")
    print("="*70)
    
    print("\nArquivos disponíveis:")
    print(f"  ✓ OSM Sudeste: {osm_file.name if osm_file.exists() else 'FALTANDO'}")
    print(f"  ✓ Municípios SP: {municipios_file.name}")
    print(f"  ✓ Setores Censitários: {setores_file.name}")
    
    print("\nPróximos passos:")
    print("  1. Configurar PostgreSQL/PostGIS")
    print("  2. Importar OSM: osm2pgsql -c -d estradas_vicinais \\")
    print(f"                   --hstore-all dados/osm/{osm_file.name}")
    print("  3. Importar IBGE: python scripts/02_importar_postgresql.py")
    print("  4. Processar: python scripts/03_processar_vicinais.py")


if __name__ == "__main__":
    main()
