"""
Script para gerar mapas usando a base REDE_COMPLETA (OSM + DER-SP)
"""

import geopandas as gpd
import folium
from pathlib import Path

BASE_DIR = Path(__file__).parent.parent
RESULTADOS = BASE_DIR / "resultados"
APP_MAPAS = BASE_DIR / "app_vicinais" / "mapas"

print("🗺️ Gerando mapas com REDE COMPLETA (OSM + DER-SP)...")

# ============================================================================
# CARREGAR REDE COMPLETA
# ============================================================================

print("\n📂 Carregando rede completa...")
rede = gpd.read_file(RESULTADOS / "rede_vicinaisOSM_DER.gpkg")
print(f"✓ {len(rede):,} segmentos carregados")
print(f"  Extensão: {rede['comprimento_m'].sum()/1000:,.2f} km")

print("\n📊 Distribuição por fonte:")
print(rede['fonte'].value_counts())

# Converter para WGS84 e simplificar
rede_wgs84 = rede.to_crs('EPSG:4326')
print("\n⚙️  Simplificando geometrias...")
rede_wgs84['geometry'] = rede_wgs84['geometry'].simplify(0.001, preserve_topology=True)

# Separar por fonte
der = rede_wgs84[rede_wgs84['fonte'] == 'DER-SP'].copy()
osm = rede_wgs84[rede_wgs84['fonte'] == 'OSM'].copy()

print(f"✓ DER-SP: {len(der):,} segmentos ({der['comprimento_m'].sum()/1000:,.2f} km)")
print(f"✓ OSM:    {len(osm):,} segmentos ({osm['comprimento_m'].sum()/1000:,.2f} km)")

center_lat = -22.5
center_lon = -48.5

# ============================================================================
# MAPA 1: REDE COMPLETA (TODAS AS CAMADAS)
# ============================================================================

print("\n🗺️ Gerando Mapa 1: Rede Completa...")

mapa_completo = folium.Map(
    location=[center_lat, center_lon],
    zoom_start=7,
    tiles='CartoDB positron',
    prefer_canvas=True
)

# Camada: Vicinais OSM (Verde)
print("  - Adicionando vicinais OSM...")
folium.GeoJson(
    osm[['geometry']],
    name=f'Vicinais OSM ({len(osm):,}) - {osm["comprimento_m"].sum()/1000:,.0f} km',
    style_function=lambda x: {
        'color': '#4CAF50',
        'weight': 1.5,
        'opacity': 0.7
    },
    show=True,
    smooth_factor=1.0
).add_to(mapa_completo)

# Camada: Malha DER-SP (Vermelho)
print("  - Adicionando malha DER-SP...")
folium.GeoJson(
    der[['geometry']],
    name=f'Malha DER-SP ({len(der):,}) - {der["comprimento_m"].sum()/1000:,.0f} km',
    style_function=lambda x: {
        'color': '#D32F2F',
        'weight': 2.5,
        'opacity': 0.8
    },
    show=True,
    smooth_factor=1.0
).add_to(mapa_completo)

folium.LayerControl(collapsed=False).add_to(mapa_completo)

arquivo = APP_MAPAS / "mapa_rede_completa.html"
mapa_completo.save(str(arquivo))
print(f"✅ Salvo: {arquivo}")

# ============================================================================
# MAPA 2: APENAS VICINAIS OSM
# ============================================================================

print("\n🗺️ Gerando Mapa 2: Apenas Vicinais OSM...")

mapa_osm = folium.Map(
    location=[center_lat, center_lon],
    zoom_start=7,
    tiles='CartoDB positron',
    prefer_canvas=True
)

folium.GeoJson(
    osm[['geometry']],
    name='Vicinais OSM',
    style_function=lambda x: {
        'color': '#2c5530',
        'weight': 1.5,
        'opacity': 0.7
    },
    smooth_factor=1.0
).add_to(mapa_osm)

arquivo = APP_MAPAS / "mapa_geral.html"
mapa_osm.save(str(arquivo))
print(f"✅ Salvo: {arquivo}")

# ============================================================================
# MAPA 3: APENAS MALHA DER-SP
# ============================================================================

print("\n🗺️ Gerando Mapa 3: Apenas Malha DER-SP...")

mapa_der = folium.Map(
    location=[center_lat, center_lon],
    zoom_start=7,
    tiles='CartoDB positron',
    prefer_canvas=True
)

folium.GeoJson(
    der[['geometry']],
    name='Malha DER-SP',
    style_function=lambda x: {
        'color': '#D32F2F',
        'weight': 2.5,
        'opacity': 0.8
    },
    smooth_factor=1.0
).add_to(mapa_der)

arquivo = APP_MAPAS / "mapa_malha_der.html"
mapa_der.save(str(arquivo))
print(f"✅ Salvo: {arquivo}")

# ============================================================================
# MAPA 4: VISÃO INTEGRADA
# ============================================================================

print("\n🗺️ Gerando Mapa 4: Visão Integrada...")

mapa_int = folium.Map(
    location=[center_lat, center_lon],
    zoom_start=7,
    tiles='CartoDB positron',
    prefer_canvas=True
)

# OSM
folium.GeoJson(
    osm[['geometry']],
    name='Vicinais OSM',
    style_function=lambda x: {
        'color': '#4CAF50',
        'weight': 1.5,
        'opacity': 0.7
    },
    show=True,
    smooth_factor=1.0
).add_to(mapa_int)

# DER
folium.GeoJson(
    der[['geometry']],
    name='Malha DER-SP',
    style_function=lambda x: {
        'color': '#D32F2F',
        'weight': 2.5,
        'opacity': 0.8
    },
    show=True,
    smooth_factor=1.0
).add_to(mapa_int)

folium.LayerControl(collapsed=False).add_to(mapa_int)

arquivo = APP_MAPAS / "mapa_visao_integrada.html"
mapa_int.save(str(arquivo))
print(f"✅ Salvo: {arquivo}")

print("\n" + "="*70)
print("✅ MAPAS DA REDE COMPLETA GERADOS!")
print("="*70)
print(f"\n📊 Estatísticas:")
print(f"  • Vicinais OSM: {len(osm):,} segmentos ({osm['comprimento_m'].sum()/1000:,.1f} km)")
print(f"  • Malha DER-SP: {len(der):,} segmentos ({der['comprimento_m'].sum()/1000:,.1f} km)")
print(f"  • TOTAL:        {len(rede):,} segmentos ({rede['comprimento_m'].sum()/1000:,.1f} km)")
