#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script 17: Download Mancha Urbana IBGE
Projeto: Identificação de Estradas Vicinais Municipais - São Paulo

Baixa as Áreas Urbanizadas do Brasil (2019) do IBGE

Autor: Sistema
Data: Janeiro/2026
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
MANCHA_DIR = IBGE_DIR / "areas_urbanizadas_2019"

# URL das áreas urbanizadas do IBGE 2019 - arquivo ZIP com todos os shapefiles
URL_MANCHA = 'https://geoftp.ibge.gov.br/organizacao_do_territorio/tipologias_do_territorio/areas_urbanizadas_do_brasil/2019/Shapefile/AreasUrbanizadas2019_Shapefile/AreasUrbanizadas2019.zip'


def download_file(url: str, destination: Path, description: str = "Downloading"):
    """Faz download de arquivo com barra de progresso"""
    
    destination.parent.mkdir(parents=True, exist_ok=True)
    
    if destination.exists():
        print(f"✓ Arquivo já existe: {destination.name}")
        return True
    
    print(f"\nBaixando: {description}")
    print(f"URL: {url}")
    print(f"Destino: {destination}")
    
    try:
        response = requests.get(url, stream=True, timeout=30)
        response.raise_for_status()
        
        total_size = int(response.headers.get('content-length', 0))
        
        with open(destination, 'wb') as f:
            with tqdm(total=total_size, unit='B', unit_scale=True, desc=description) as pbar:
                for chunk in response.iter_content(chunk_size=8192):
                    if chunk:
                        f.write(chunk)
                        pbar.update(len(chunk))
        
        print(f"✓ Download concluído: {destination.name}")
        return True
        
    except Exception as e:
        print(f"✗ Erro ao baixar {description}: {e}")
        if destination.exists():
            destination.unlink()
        return False


def extract_zip(zip_path: Path, extract_to: Path):
    """Extrai arquivo ZIP"""
    
    if not zip_path.exists():
        print(f"✗ Arquivo não encontrado: {zip_path}")
        return False
    
    print(f"\nExtraindo: {zip_path.name}")
    print(f"Destino: {extract_to}")
    
    try:
        extract_to.mkdir(parents=True, exist_ok=True)
        
        with zipfile.ZipFile(zip_path, 'r') as zip_ref:
            zip_ref.extractall(extract_to)
        
        print(f"✓ Extração concluída")
        
        # Lista arquivos extraídos
        print("\nArquivos extraídos:")
        for f in sorted(extract_to.rglob('*')):
            if f.is_file():
                size_mb = f.stat().st_size / (1024 * 1024)
                print(f"  - {f.relative_to(extract_to)} ({size_mb:.2f} MB)")
        
        return True
        
    except Exception as e:
        print(f"✗ Erro ao extrair: {e}")
        return False


def main():
    """Função principal"""
    
    print("=" * 80)
    print("DOWNLOAD MANCHA URBANA IBGE")
    print("=" * 80)
    
    # Cria diretórios
    MANCHA_DIR.mkdir(parents=True, exist_ok=True)
    
    # Download
    zip_file = IBGE_DIR / "Areas_Urbanizadas_do_Brasil_2019.zip"
    
    if download_file(URL_MANCHA, zip_file, "Áreas Urbanizadas do Brasil 2019"):
        # Extrai
        if extract_zip(zip_file, MANCHA_DIR):
            print("\n" + "=" * 80)
            print("DOWNLOAD CONCLUÍDO COM SUCESSO")
            print("=" * 80)
            print(f"\nArquivos em: {MANCHA_DIR}")
            print("\nPróximos passos:")
            print("1. Importar para o PostgreSQL/PostGIS")
            print("2. Filtrar apenas áreas de São Paulo")
            print("3. Usar para exclusão de ruas urbanas")
            return 0
    
    print("\n✗ Processo falhou")
    return 1


if __name__ == '__main__':
    sys.exit(main())
