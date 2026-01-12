"""
Script para gerar mapas com as TRÊS BASES sempre visíveis
Base 1: Original (5 filtros)
Base 2: Simples (buffer DER)
Base 3: Filtrada por Tipo (highway)
"""

import geopandas as gpd
import folium
from pathlib import Path

BASE_DIR = Path(__file__).parent.parent
RESULTADOS = BASE_DIR / "resultados"
APP_MAPAS = BASE_DIR / "app_vicinais" / "mapas"

print("🗺️ Gerando mapas com as TRÊS BASES sempre visíveis...")

# ============================================================================
# CARREGAR AS TRÊS BASES
# ============================================================================

print("\n📂 Carregando as três bases...")

# Base 1: Metodologia Original (5 filtros)
print("  1. Base Original (vicinais_sp.gpkg)...")
base1 = gpd.read_file(RESULTADOS / "vicinais_sp.gpkg")
base1_wgs84 = base1.to_crs('EPSG:4326')
base1_wgs84['geometry'] = base1_wgs84['geometry'].simplify(0.001, preserve_topology=True)
print(f"     ✓ {len(base1):,} vicinais | {base1['comprimento_m'].sum()/1000:,.1f} km")

# Base 2: Metodologia Simples
print("  2. Base Simples (vicinais_simples.gpkg)...")
base2 = gpd.read_file(RESULTADOS / "vicinais_simples.gpkg")
base2_wgs84 = base2.to_crs('EPSG:4326')
base2_wgs84['geometry'] = base2_wgs84['geometry'].simplify(0.001, preserve_topology=True)
print(f"     ✓ {len(base2):,} vicinais | {base2['comprimento_m'].sum()/1000:,.1f} km")

# Base 3: Filtrada por Tipo
print("  3. Base Filtrada (vicinais_filtrado_tipo.gpkg)...")
base3 = gpd.read_file(RESULTADOS / "vicinais_filtrado_tipo.gpkg")
base3_wgs84 = base3.to_crs('EPSG:4326')
base3_wgs84['geometry'] = base3_wgs84['geometry'].simplify(0.001, preserve_topology=True)
print(f"     ✓ {len(base3):,} vicinais | {base3['comprimento_m'].sum()/1000:,.1f} km")

# Malha DER-SP
print("  4. Malha DER-SP...")
rede = gpd.read_file(RESULTADOS / "rede_vicinaisOSM_DER.gpkg")
der = rede[rede['fonte'] == 'DER-SP'].copy()
der_wgs84 = der.to_crs('EPSG:4326')
der_wgs84['geometry'] = der_wgs84['geometry'].simplify(0.001, preserve_topology=True)
print(f"     ✓ {len(der):,} trechos | {der['comprimento_m'].sum()/1000:,.1f} km")

center_lat = -22.5
center_lon = -48.5

# ============================================================================
# MAPA 1: COMPARATIVO DAS TRÊS BASES
# ============================================================================

print("\n🗺️ Mapa 1: Comparativo das Três Bases...")

mapa1 = folium.Map(
    location=[center_lat, center_lon],
    zoom_start=7,
    tiles='CartoDB positron',
    prefer_canvas=True
)

# Base 1 (Azul)
folium.GeoJson(
    base1_wgs84[['geometry']],
    name='Base 1: Original (125.944) | 5 filtros: highway + ref + DER buffer + urbano + 200m',
    style_function=lambda x: {'color': '#2196F3', 'weight': 1, 'opacity': 0.6},
    show=False,
    smooth_factor=1.0
).add_to(mapa1)

# Base 2 (Laranja)
folium.GeoJson(
    base2_wgs84[['geometry']],
    name='Base 2: Simples (379.742) | 1 filtro: buffer DER 200m',
    style_function=lambda x: {'color': '#FF9800', 'weight': 1, 'opacity': 0.6},
    show=False,
    smooth_factor=1.0
).add_to(mapa1)

# Base 3 (Verde) - Ativa por padrão
folium.GeoJson(
    base3_wgs84[['geometry']],
    name='Base 3: Filtrada (168.667) | 3 filtros: highway + ref IS NULL + 200m ✅',
    style_function=lambda x: {'color': '#4CAF50', 'weight': 1.5, 'opacity': 0.7},
    show=True,
    smooth_factor=1.0
).add_to(mapa1)

folium.LayerControl(collapsed=False).add_to(mapa1)

arquivo = APP_MAPAS / "mapa_comparativo_bases.html"
mapa1.save(str(arquivo))
print(f"   ✅ {arquivo.name}")

# ============================================================================
# MAPA 2: BASE 3 + MALHA DER-SP
# ============================================================================

print("\n🗺️ Mapa 2: Base 3 + Malha DER-SP...")

mapa2 = folium.Map(
    location=[center_lat, center_lon],
    zoom_start=7,
    tiles='CartoDB positron',
    prefer_canvas=True
)

# Vicinais Base 3
folium.GeoJson(
    base3_wgs84[['geometry']],
    name='Vicinais (Base 3) - 168.667 segmentos',
    style_function=lambda x: {'color': '#4CAF50', 'weight': 1.5, 'opacity': 0.7},
    show=True,
    smooth_factor=1.0
).add_to(mapa2)

# Malha DER
folium.GeoJson(
    der_wgs84[['geometry']],
    name='Malha DER-SP - 4.779 trechos',
    style_function=lambda x: {'color': '#D32F2F', 'weight': 2.5, 'opacity': 0.8},
    show=True,
    smooth_factor=1.0
).add_to(mapa2)

folium.LayerControl(collapsed=False).add_to(mapa2)

arquivo = APP_MAPAS / "mapa_base3_der.html"
mapa2.save(str(arquivo))
print(f"   ✅ {arquivo.name}")

# ============================================================================
# MAPA 3: TODAS AS BASES + DER
# ============================================================================

print("\n🗺️ Mapa 3: Todas as Bases + DER...")

mapa3 = folium.Map(
    location=[center_lat, center_lon],
    zoom_start=7,
    tiles='CartoDB positron',
    prefer_canvas=True
)

# Base 1
folium.GeoJson(
    base1_wgs84[['geometry']],
    name='Base 1: Original (125.944)',
    style_function=lambda x: {'color': '#2196F3', 'weight': 1, 'opacity': 0.6},
    show=False,
    smooth_factor=1.0
).add_to(mapa3)

# Base 2
folium.GeoJson(
    base2_wgs84[['geometry']],
    name='Base 2: Simples (379.742)',
    style_function=lambda x: {'color': '#FF9800', 'weight': 1, 'opacity': 0.6},
    show=False,
    smooth_factor=1.0
).add_to(mapa3)

# Base 3
folium.GeoJson(
    base3_wgs84[['geometry']],
    name='Base 3: Filtrada (168.667) ✅',
    style_function=lambda x: {'color': '#4CAF50', 'weight': 1.5, 'opacity': 0.7},
    show=True,
    smooth_factor=1.0
).add_to(mapa3)

# Malha DER
folium.GeoJson(
    der_wgs84[['geometry']],
    name='Malha DER-SP (4.779)',
    style_function=lambda x: {'color': '#D32F2F', 'weight': 2.5, 'opacity': 0.8},
    show=True,
    smooth_factor=1.0
).add_to(mapa3)

folium.LayerControl(collapsed=False).add_to(mapa3)

arquivo = APP_MAPAS / "mapa_visao_integrada.html"
mapa3.save(str(arquivo))
print(f"   ✅ {arquivo.name}")

# ============================================================================
# MAPA 4: BASE 1 vs BASE 3 (comparação metodológica)
# ============================================================================

print("\n🗺️ Mapa 4: Base 1 vs Base 3 (Comparação Metodológica)...")

mapa4 = folium.Map(
    location=[center_lat, center_lon],
    zoom_start=7,
    tiles='CartoDB positron',
    prefer_canvas=True
)

# Base 1
folium.GeoJson(
    base1_wgs84[['geometry']],
    name='Base 1: Original - 5 filtros (125.944)',
    style_function=lambda x: {'color': '#2196F3', 'weight': 1.5, 'opacity': 0.7},
    show=True,
    smooth_factor=1.0
).add_to(mapa4)

# Base 3
folium.GeoJson(
    base3_wgs84[['geometry']],
    name='Base 3: Filtrada - 3 filtros (168.667) ✅',
    style_function=lambda x: {'color': '#4CAF50', 'weight': 1.5, 'opacity': 0.7},
    show=True,
    smooth_factor=1.0
).add_to(mapa4)

folium.LayerControl(collapsed=False).add_to(mapa4)

arquivo = APP_MAPAS / "mapa_base1_vs_base3.html"
mapa4.save(str(arquivo))
print(f"   ✅ {arquivo.name}")

# ============================================================================
# MAPA 5: APENAS MALHA DER
# ============================================================================

print("\n🗺️ Mapa 5: Apenas Malha DER-SP...")

mapa5 = folium.Map(
    location=[center_lat, center_lon],
    zoom_start=7,
    tiles='CartoDB positron',
    prefer_canvas=True
)

folium.GeoJson(
    der_wgs84[['geometry']],
    name='Malha DER-SP',
    style_function=lambda x: {'color': '#D32F2F', 'weight': 2.5, 'opacity': 0.8},
    smooth_factor=1.0
).add_to(mapa5)

arquivo = APP_MAPAS / "mapa_malha_der.html"
mapa5.save(str(arquivo))
print(f"   ✅ {arquivo.name}")

# Atualizar mapa_geral.html com Base 3
arquivo_geral = APP_MAPAS / "mapa_geral.html"
mapa2.save(str(arquivo_geral))

print("\n" + "="*70)
print("✅ TODOS OS MAPAS GERADOS COM AS TRÊS BASES!")
print("="*70)
print("\n📊 Resumo:")
print(f"  Base 1 (Original):  {len(base1):,} vicinais | 5 filtros")
print(f"  Base 2 (Simples):   {len(base2):,} vicinais | 1 filtro")
print(f"  Base 3 (Filtrada):  {len(base3):,} vicinais | 3 filtros ✅")
print(f"  Malha DER-SP:       {len(der):,} trechos")
