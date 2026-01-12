#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
MERGE REDE COMPLETA - Vicinais OSM + Malha DER-SP
"""

from pathlib import Path
import geopandas as gpd
import pandas as pd

print("="*70)
print("MERGE REDE COMPLETA - VICINAIS OSM + MALHA DER-SP")
print("="*70)

# Caminhos
der_dir = Path("D:/ESTUDO_VICINAIS/dados/der/MALHA_RODOVIARIA")
vicinais_file = Path("D:/ESTUDO_VICINAIS/resultados/vicinais_sp.gpkg")
output_dir = Path("D:/ESTUDO_VICINAIS/resultados")
output_file = output_dir / "rede_vicinaisOSM_DER.gpkg"

# 1. Carregar Malha DER-SP
print("\n1. Carregando Malha DER-SP...")
der_shp = der_dir / "MALHA_OUT.shp"
gdf_der = gpd.read_file(der_shp)
print(f"✓ {len(gdf_der):,} segmentos DER-SP carregados")
print(f"  CRS original: {gdf_der.crs}")

# Reprojetar DER para WGS84
if gdf_der.crs != 'EPSG:4326':
    print(f"  Reprojetando para EPSG:4326...")
    gdf_der = gdf_der.to_crs('EPSG:4326')

# Calcular comprimento em metros
gdf_der['comprimento_m'] = gdf_der.geometry.to_crs('EPSG:31983').length

# Padronizar campos DER
gdf_der_padrao = gpd.GeoDataFrame({
    'id': 'DER_' + gdf_der.index.astype(str),
    'fonte': 'DER-SP',
    'tipo_via': gdf_der['jurisdicao'] if 'jurisdicao' in gdf_der.columns else 'Estadual',
    'nome': gdf_der['rodovia'] if 'rodovia' in gdf_der.columns else None,
    'ref': gdf_der['rodovia'] if 'rodovia' in gdf_der.columns else None,
    'superficie': None,
    'maxspeed': None,
    'lanes': None,
    'oneway': None,
    'comprimento_m': gdf_der['comprimento_m'],
    'geometry': gdf_der.geometry
}, crs='EPSG:4326')

print(f"✓ DER-SP padronizado")
print(f"  Extensão total: {gdf_der_padrao['comprimento_m'].sum()/1000:,.2f} km")

# 2. Carregar Vicinais OSM
print("\n2. Carregando Vicinais OSM...")
gdf_osm = gpd.read_file(vicinais_file)
print(f"✓ {len(gdf_osm):,} segmentos OSM carregados")
print(f"  CRS: {gdf_osm.crs}")

# Padronizar campos OSM
gdf_osm_padrao = gpd.GeoDataFrame({
    'id': 'OSM_' + gdf_osm['osm_id'].astype(str),
    'fonte': 'OSM',
    'tipo_via': gdf_osm['highway'],
    'nome': gdf_osm['name'],
    'ref': gdf_osm['ref'],
    'superficie': gdf_osm['surface'],
    'maxspeed': gdf_osm['maxspeed'],
    'lanes': gdf_osm['lanes'],
    'oneway': gdf_osm['oneway'],
    'comprimento_m': gdf_osm['comprimento_m'],
    'geometry': gdf_osm.geometry
}, crs='EPSG:4326')

print(f"✓ OSM padronizado")
print(f"  Extensão total: {gdf_osm_padrao['comprimento_m'].sum()/1000:,.2f} km")

# 3. Merge das redes
print("\n3. Mesclando redes...")
gdf_rede = pd.concat([gdf_der_padrao, gdf_osm_padrao], ignore_index=True)

print(f"✓ Rede completa mesclada")
print(f"  Total: {len(gdf_rede):,} segmentos")
print(f"  Extensão total: {gdf_rede['comprimento_m'].sum()/1000:,.2f} km")

# 4. Estatísticas
print("\n📊 ESTATÍSTICAS DA REDE:")
print(f"  DER-SP:    {len(gdf_der_padrao):,} segmentos ({gdf_der_padrao['comprimento_m'].sum()/1000:,.2f} km)")
print(f"  OSM:       {len(gdf_osm_padrao):,} segmentos ({gdf_osm_padrao['comprimento_m'].sum()/1000:,.2f} km)")
print(f"  TOTAL:     {len(gdf_rede):,} segmentos ({gdf_rede['comprimento_m'].sum()/1000:,.2f} km)")

print("\n  Distribuição por fonte:")
print(gdf_rede['fonte'].value_counts())

# 5. Exportar
print(f"\n4. Exportando rede completa...")
print(f"  Arquivo: {output_file.name}")
gdf_rede.to_file(output_file, driver='GPKG', layer='rede_completa')

file_size = output_file.stat().st_size / (1024*1024)
print(f"✓ Exportado com sucesso!")
print(f"  Tamanho: {file_size:.2f} MB")

print("\n" + "="*70)
print("✓ REDE COMPLETA GERADA!")
print("="*70)
print(f"\nArquivo: {output_file}")
print("\nCampos disponíveis:")
print("  - id: identificador único")
print("  - fonte: DER-SP ou OSM")
print("  - tipo_via: classificação (highway/jurisdicao)")
print("  - nome: nome da via")
print("  - ref: referência (SP-xxx, BR-xxx)")
print("  - superficie: tipo de pavimento (OSM)")
print("  - maxspeed: velocidade máxima (OSM)")
print("  - lanes: número de faixas (OSM)")
print("  - oneway: sentido único (OSM)")
print("  - comprimento_m: extensão em metros")
print("  - geometry: geometria LineString")
