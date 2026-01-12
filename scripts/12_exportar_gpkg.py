#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EXPORTAR VICINAIS - GeoPackage
"""

import sys
from pathlib import Path
import geopandas as gpd
from sqlalchemy import create_engine

sys.path.append(str(Path(__file__).parent))
from config import DB_CONNECTION_STRING, DB_SCHEMA

print("="*70)
print("EXPORTANDO VICINAIS PARA GEOPACKAGE")
print("="*70)

# Criar diretório de saída
output_dir = Path(__file__).parent.parent / "resultados"
output_dir.mkdir(exist_ok=True)

output_file = output_dir / "vicinais_sp.gpkg"

print(f"\nLendo vicinais do PostgreSQL...")
engine = create_engine(DB_CONNECTION_STRING)

gdf = gpd.read_postgis(
    f"SELECT * FROM {DB_SCHEMA}.vicinais_sp",
    engine,
    geom_col='geometry'
)

print(f"✓ {len(gdf):,} vicinais lidas")
print(f"  CRS: {gdf.crs}")
print(f"  Extensão total: {gdf['comprimento_m'].sum()/1000:,.2f} km")

print(f"\nExportando para: {output_file.name}")
gdf.to_file(output_file, driver='GPKG', layer='vicinais_sp')

file_size = output_file.stat().st_size / (1024*1024)
print(f"✓ Exportado com sucesso!")
print(f"  Tamanho: {file_size:.2f} MB")

print("\n" + "="*70)
print("✓ CONCLUÍDO")
print("="*70)
print(f"\nArquivo: {output_file}")
print("\nAbra no QGIS para visualizar")

engine.dispose()
