#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
CONVERTER CSVs OD PARA VETORES DE PONTOS
"""

import sys
from pathlib import Path
import pandas as pd
import geopandas as gpd
from shapely.geometry import Point

print("="*70)
print("CONVERTENDO CSVs OD PARA VETORES DE PONTOS")
print("="*70)

# Diretórios
od_dir = Path(__file__).parent.parent / "dados" / "od_matrix"
output_dir = Path(__file__).parent.parent / "resultados"
output_dir.mkdir(exist_ok=True)

# Listar CSVs
csv_files = list(od_dir.glob("*.csv"))
print(f"\n{len(csv_files)} arquivos CSV encontrados:")
for f in csv_files:
    print(f"  - {f.name}")

for csv_file in csv_files:
    print(f"\n{'='*70}")
    print(f"Processando: {csv_file.name}")
    print(f"{'='*70}")
    
    # Ler CSV
    df = pd.read_csv(csv_file, sep=';')
    print(f"✓ {len(df):,} pares OD lidos")
    print(f"  Colunas: {', '.join(df.columns.tolist())}")
    
    # Adicionar ID único para cada par OD
    df['par_id'] = range(1, len(df) + 1)
    
    # Criar GeoDataFrame de ORIGENS preservando todos os dados
    print("\n1. Criando pontos de ORIGEM...")
    geometry_o = [Point(xy) for xy in zip(df['X_O'], df['Y_O'])]
    gdf_origem = gpd.GeoDataFrame(
        df.copy(),
        geometry=geometry_o,
        crs='EPSG:4326'
    )
    gdf_origem['tipo_ponto'] = 'ORIGEM'
    
    # Criar GeoDataFrame de DESTINOS preservando todos os dados
    print("2. Criando pontos de DESTINO...")
    geometry_d = [Point(xy) for xy in zip(df['X_D'], df['Y_D'])]
    gdf_destino = gpd.GeoDataFrame(
        df.copy(),
        geometry=geometry_d,
        crs='EPSG:4326'
    )
    gdf_destino['tipo_ponto'] = 'DESTINO'
    
    # Concatenar origens e destinos
    print("3. Combinando origens e destinos...")
    gdf_all = pd.concat([gdf_origem, gdf_destino], ignore_index=True)
    
    print(f"✓ {len(gdf_all):,} pontos criados ({len(df):,} origens + {len(df):,} destinos)")
    
    # Exportar para Shapefile
    base_name = csv_file.stem
    output_file = output_dir / f"{base_name}_pontos.shp"
    
    print(f"\n4. Exportando para: {output_file.name}")
    gdf_all.to_file(output_file, driver='ESRI Shapefile')
    
    file_size = output_file.stat().st_size / 1024
    print(f"✓ Exportado: {len(gdf_all):,} pontos")
    print(f"  Tamanho: {file_size:.2f} KB")
    print(f"  CRS: {gdf_all.crs}")
    print(f"  Campos preservados: par_id, X_O, Y_O, X_D, Y_D, tipo_ponto")

print("\n" + "="*70)
print("✓ CONVERSÃO CONCLUÍDA!")
print("="*70)
print(f"\nArquivos gerados em: {output_dir}")
for shp in output_dir.glob("*_pontos.shp"):
    print(f"  - {shp.name}")
