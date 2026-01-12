"""
Script para gerar mapas OTIMIZADOS com simplificação de geometrias
Mantém todas as vicinais mas simplifica para melhor performance web
"""

import geopandas as gpd
import folium
import json
from pathlib import Path

# Diretórios
BASE_DIR = Path(__file__).parent.parent
RESULTADOS = BASE_DIR / "resultados"
APP_MAPAS = BASE_DIR / "app_vicinais" / "mapas"

print("🗺️ Gerando mapas OTIMIZADOS para web...")

# ============================================================================
# CARREGAR E SIMPLIFICAR DADOS
# ============================================================================

print("\n📂 Carregando e simplificando bases...")

# Tolerância de simplificação (em graus, ~100m)
TOLERANCIA = 0.001

# Base 1: Metodologia Original
print("  - Carregando Base 1...")
try:
    base1 = gpd.read_file(RESULTADOS / "vicinais_sp.gpkg")
    base1_wgs84 = base1.to_crs('EPSG:4326')
    print(f"    Original: {len(base1):,} vicinais")
    base1_wgs84['geometry'] = base1_wgs84['geometry'].simplify(TOLERANCIA, preserve_topology=True)
    print(f"    ✓ Simplificada")
except Exception as e:
    print(f"    ✗ Erro: {e}")
    base1_wgs84 = None

# Base 2: Metodologia Simples
print("  - Carregando Base 2...")
try:
    base2 = gpd.read_file(RESULTADOS / "vicinais_simples.gpkg")
    base2_wgs84 = base2.to_crs('EPSG:4326')
    print(f"    Original: {len(base2):,} vicinais")
    base2_wgs84['geometry'] = base2_wgs84['geometry'].simplify(TOLERANCIA, preserve_topology=True)
    print(f"    ✓ Simplificada")
except Exception as e:
    print(f"    ✗ Erro: {e}")
    base2_wgs84 = None

# Base 3: Filtrada por Tipo
print("  - Carregando Base 3...")
base3 = gpd.read_file(RESULTADOS / "vicinais_filtrado_tipo.gpkg")
base3_wgs84 = base3.to_crs('EPSG:4326')
print(f"    Original: {len(base3):,} vicinais")
base3_wgs84['geometry'] = base3_wgs84['geometry'].simplify(TOLERANCIA, preserve_topology=True)
print(f"    ✓ Simplificada")

center_lat = -22.5
center_lon = -48.5

# ============================================================================
# MAPA 1: COMPARATIVO OTIMIZADO
# ============================================================================

print("\n🗺️ Gerando Mapa Comparativo OTIMIZADO...")

mapa_comp = folium.Map(
    location=[center_lat, center_lon],
    zoom_start=7,
    tiles='CartoDB positron',
    prefer_canvas=True  # Melhor performance
)

# Base 1
if base1_wgs84 is not None:
    print("  - Adicionando Base 1...")
    folium.GeoJson(
        base1_wgs84[['geometry']],
        name='Base 1: Original (125.944) - 5 filtros',
        style_function=lambda x: {
            'color': '#2196F3',
            'weight': 1,
            'opacity': 0.6
        },
        show=False,
        smooth_factor=1.0
    ).add_to(mapa_comp)

# Base 2
if base2_wgs84 is not None:
    print("  - Adicionando Base 2...")
    folium.GeoJson(
        base2_wgs84[['geometry']],
        name='Base 2: Simples (379.742) - buffer DER',
        style_function=lambda x: {
            'color': '#FF9800',
            'weight': 1,
            'opacity': 0.6
        },
        show=False,
        smooth_factor=1.0
    ).add_to(mapa_comp)

# Base 3
print("  - Adicionando Base 3...")
folium.GeoJson(
    base3_wgs84[['geometry']],
    name='Base 3: Por Tipo (168.667) - highway ✅',
    style_function=lambda x: {
        'color': '#4CAF50',
        'weight': 1.5,
        'opacity': 0.7
    },
    show=True,
    smooth_factor=1.0
).add_to(mapa_comp)

folium.LayerControl(collapsed=False).add_to(mapa_comp)

arquivo = APP_MAPAS / "mapa_comparativo_bases.html"
mapa_comp.save(str(arquivo))
print(f"✅ Salvo: {arquivo}")

# ============================================================================
# MAPA 2: BASE 3 ISOLADA
# ============================================================================

print("\n🗺️ Gerando Mapa Base 3 OTIMIZADO...")

mapa_b3 = folium.Map(
    location=[center_lat, center_lon],
    zoom_start=7,
    tiles='CartoDB positron',
    prefer_canvas=True
)

folium.GeoJson(
    base3_wgs84[['geometry']],
    name='Vicinais SP - Base Filtrada',
    style_function=lambda x: {
        'color': '#2c5530',
        'weight': 1.5,
        'opacity': 0.7
    },
    smooth_factor=1.0
).add_to(mapa_b3)

folium.LayerControl().add_to(mapa_b3)

arquivo = APP_MAPAS / "mapa_geral.html"
mapa_b3.save(str(arquivo))
print(f"✅ Salvo: {arquivo}")

# ============================================================================
# MAPA 3: BASE 1 vs BASE 3
# ============================================================================

if base1_wgs84 is not None:
    print("\n🗺️ Gerando Mapa Base 1 vs 3 OTIMIZADO...")
    
    mapa_comp13 = folium.Map(
        location=[center_lat, center_lon],
        zoom_start=7,
        tiles='CartoDB positron',
        prefer_canvas=True
    )
    
    folium.GeoJson(
        base1_wgs84[['geometry']],
        name='Base 1: Original (125.944)',
        style_function=lambda x: {
            'color': '#2196F3',
            'weight': 1.5,
            'opacity': 0.7
        },
        show=False,
        smooth_factor=1.0
    ).add_to(mapa_comp13)
    
    folium.GeoJson(
        base3_wgs84[['geometry']],
        name='Base 3: Por Tipo (168.667)',
        style_function=lambda x: {
            'color': '#4CAF50',
            'weight': 1.5,
            'opacity': 0.7
        },
        show=True,
        smooth_factor=1.0
    ).add_to(mapa_comp13)
    
    folium.LayerControl(collapsed=False).add_to(mapa_comp13)
    
    arquivo = APP_MAPAS / "mapa_base1_vs_base3.html"
    mapa_comp13.save(str(arquivo))
    print(f"✅ Salvo: {arquivo}")

# ============================================================================
# MAPA 4: VISÃO INTEGRADA SIMPLIFICADA
# ============================================================================

print("\n🗺️ Gerando Visão Integrada OTIMIZADA...")

mapa_int = folium.Map(
    location=[center_lat, center_lon],
    zoom_start=7,
    tiles='CartoDB positron',
    prefer_canvas=True
)

# Apenas Base 3 para performance
folium.GeoJson(
    base3_wgs84[['geometry']],
    name='Vicinais (Base 3)',
    style_function=lambda x: {
        'color': '#4CAF50',
        'weight': 1.5,
        'opacity': 0.7
    },
    smooth_factor=1.0
).add_to(mapa_int)

folium.LayerControl().add_to(mapa_int)

arquivo = APP_MAPAS / "mapa_visao_integrada.html"
mapa_int.save(str(arquivo))
print(f"✅ Salvo: {arquivo}")

print("\n" + "="*70)
print("✅ MAPAS OTIMIZADOS GERADOS COM SUCESSO!")
print("="*70)
print("\n📊 Benefícios:")
print("  • Geometrias simplificadas (~100m tolerância)")
print("  • Apenas atributos essenciais (geometry)")
print("  • Canvas rendering para melhor performance")
print("  • Smooth factor otimizado")
print("\n⚠️  Os mapas contêm TODAS as vicinais, mas com geometrias simplificadas")
print("    para melhor performance no navegador web.")
