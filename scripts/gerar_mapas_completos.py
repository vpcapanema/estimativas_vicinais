"""
Script para gerar mapas comparativos COMPLETOS das três bases de vicinais
SEM amostragem - todas as vicinais de cada base
"""

import geopandas as gpd
import folium
import json
from pathlib import Path

# Diretórios
BASE_DIR = Path(__file__).parent.parent
RESULTADOS = BASE_DIR / "resultados"
DADOS = BASE_DIR / "dados"
APP_MAPAS = BASE_DIR / "app_vicinais" / "mapas"

print("🗺️ Gerando mapas COMPLETOS (sem amostragem)...")

# ============================================================================
# CARREGAR DADOS COMPLETOS
# ============================================================================

print("\n📂 Carregando bases COMPLETAS...")

# Base 1: Metodologia Original
print("  - Carregando Base 1 (Metodologia Original)...")
try:
    base1 = gpd.read_file(RESULTADOS / "vicinais_sp.gpkg")
    base1_wgs84 = base1.to_crs('EPSG:4326')
    print(f"    ✓ Base 1: {len(base1):,} vicinais")
except Exception as e:
    print(f"    ✗ Base 1 não encontrada: {e}")
    base1_wgs84 = None

# Base 2: Metodologia Simples
print("  - Carregando Base 2 (Metodologia Simples)...")
try:
    base2 = gpd.read_file(RESULTADOS / "vicinais_simples.gpkg")
    base2_wgs84 = base2.to_crs('EPSG:4326')
    print(f"    ✓ Base 2: {len(base2):,} vicinais")
except Exception as e:
    print(f"    ✗ Base 2 não encontrada: {e}")
    base2_wgs84 = None

# Base 3: Filtrada por Tipo
print("  - Carregando Base 3 (Filtrada por Tipo)...")
base3 = gpd.read_file(RESULTADOS / "vicinais_filtrado_tipo.gpkg")
base3_wgs84 = base3.to_crs('EPSG:4326')
print(f"    ✓ Base 3: {len(base3):,} vicinais")

# Centro do Estado de SP
center_lat = -22.5
center_lon = -48.5

# ============================================================================
# MAPA 1: COMPARATIVO DAS TRÊS BASES - COMPLETO
# ============================================================================

print("\n🗺️ Gerando Mapa 1: Comparativo COMPLETO das Três Bases...")

mapa_comparativo = folium.Map(
    location=[center_lat, center_lon],
    zoom_start=7,
    tiles='CartoDB positron'
)

# BASE 1: Metodologia Original (Azul) - COMPLETA
if base1_wgs84 is not None:
    print("  - Adicionando Base 1 COMPLETA (todas as vicinais)...")
    
    geojson1 = json.loads(base1_wgs84.to_json())
    
    folium.GeoJson(
        geojson1,
        name='Base 1: Metodologia Original (5 filtros) - 125.944 vicinais',
        style_function=lambda x: {
            'color': '#2196F3',
            'weight': 1.5,
            'opacity': 0.6
        },
        show=False
    ).add_to(mapa_comparativo)
    
    print(f"    ✓ {len(base1):,} vicinais adicionadas")

# BASE 2: Metodologia Simples (Laranja) - COMPLETA
if base2_wgs84 is not None:
    print("  - Adicionando Base 2 COMPLETA (todas as vicinais)...")
    
    geojson2 = json.loads(base2_wgs84.to_json())
    
    folium.GeoJson(
        geojson2,
        name='Base 2: Metodologia Simples (buffer DER) - 379.742 vicinais',
        style_function=lambda x: {
            'color': '#FF9800',
            'weight': 1.5,
            'opacity': 0.6
        },
        show=False
    ).add_to(mapa_comparativo)
    
    print(f"    ✓ {len(base2):,} vicinais adicionadas")

# BASE 3: Filtrada por Tipo (Verde) - COMPLETA E ATIVA
print("  - Adicionando Base 3 COMPLETA (todas as vicinais)...")

geojson3 = json.loads(base3_wgs84.to_json())

folium.GeoJson(
    geojson3,
    name='Base 3: Filtrada por Tipo (highway) - 168.667 vicinais ✅',
    style_function=lambda x: {
        'color': '#4CAF50',
        'weight': 1.5,
        'opacity': 0.7
    },
    show=True
).add_to(mapa_comparativo)

print(f"    ✓ {len(base3):,} vicinais adicionadas")

# Adicionar controle de camadas
folium.LayerControl(collapsed=False).add_to(mapa_comparativo)

# Salvar
arquivo_comparativo = APP_MAPAS / "mapa_comparativo_bases.html"
mapa_comparativo.save(str(arquivo_comparativo))
print(f"✅ Mapa comparativo COMPLETO salvo: {arquivo_comparativo}")

# ============================================================================
# MAPA 2: APENAS BASE 3 (RECOMENDADA) - COMPLETA
# ============================================================================

print("\n🗺️ Gerando Mapa 2: Base 3 COMPLETA (Recomendada)...")

mapa_base3 = folium.Map(
    location=[center_lat, center_lon],
    zoom_start=7,
    tiles='CartoDB positron'
)

# Adicionar Base 3 completa
folium.GeoJson(
    geojson3,
    name='Vicinais SP - Base Filtrada por Tipo',
    style_function=lambda x: {
        'color': '#2c5530',
        'weight': 1.5,
        'opacity': 0.7
    }
).add_to(mapa_base3)

# Adicionar controles
folium.LayerControl().add_to(mapa_base3)

arquivo_base3 = APP_MAPAS / "mapa_base3_completa.html"
mapa_base3.save(str(arquivo_base3))
print(f"✅ Mapa Base 3 COMPLETO salvo: {arquivo_base3}")

# ============================================================================
# MAPA 3: BASE 1 vs BASE 3 (COMPARAÇÃO METODOLÓGICA)
# ============================================================================

if base1_wgs84 is not None:
    print("\n🗺️ Gerando Mapa 3: Comparação Base 1 vs Base 3...")
    
    mapa_comparacao = folium.Map(
        location=[center_lat, center_lon],
        zoom_start=7,
        tiles='CartoDB positron'
    )
    
    # Base 1
    folium.GeoJson(
        geojson1,
        name='Base 1: Original (5 filtros) - 125.944',
        style_function=lambda x: {
            'color': '#2196F3',
            'weight': 1.5,
            'opacity': 0.7
        },
        show=False
    ).add_to(mapa_comparacao)
    
    # Base 3
    folium.GeoJson(
        geojson3,
        name='Base 3: Filtrada por Tipo - 168.667',
        style_function=lambda x: {
            'color': '#4CAF50',
            'weight': 1.5,
            'opacity': 0.7
        },
        show=True
    ).add_to(mapa_comparacao)
    
    folium.LayerControl(collapsed=False).add_to(mapa_comparacao)
    
    arquivo_comp = APP_MAPAS / "mapa_base1_vs_base3.html"
    mapa_comparacao.save(str(arquivo_comp))
    print(f"✅ Mapa comparativo Base 1 vs 3 salvo: {arquivo_comp}")

# ============================================================================
# SUBSTITUIR MAPA GERAL
# ============================================================================

print("\n🗺️ Atualizando mapa_geral.html com Base 3 COMPLETA...")

# Salvar também como mapa_geral.html
arquivo_geral = APP_MAPAS / "mapa_geral.html"
mapa_base3.save(str(arquivo_geral))
print(f"✅ mapa_geral.html atualizado com base COMPLETA: {arquivo_geral}")

print("\n" + "="*70)
print("✅ TODOS OS MAPAS COMPLETOS FORAM GERADOS!")
print("="*70)
print("\n⚠️  IMPORTANTE: Os mapas agora contêm TODAS as vicinais de cada base.")
print("    Isso pode resultar em arquivos HTML grandes, mas mostra a rede completa.")
print("\nArquivos gerados:")
print(f"  1. {arquivo_comparativo} - Comparativo das 3 bases COMPLETAS")
print(f"  2. {arquivo_base3} - Base 3 isolada COMPLETA")
print(f"  3. {arquivo_geral} - Base 3 COMPLETA (substitui mapa_geral)")
if base1_wgs84 is not None:
    print(f"  4. {arquivo_comp} - Base 1 vs Base 3 COMPLETAS")
