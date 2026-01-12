"""
Gera dados estatísticos e cria visualizações para a aplicação web
de Estradas Vicinais SP
"""

import geopandas as gpd
import pandas as pd
import json
import folium
from folium.plugins import MarkerCluster
import numpy as np

print("=" * 80)
print("GERANDO DADOS E VISUALIZAÇÕES PARA APLICAÇÃO WEB")
print("=" * 80)

# 1. CARREGAR DADOS
print("\n[1/5] Carregando dados...")
vicinais = gpd.read_file('resultados/vicinais_filtrado_tipo.gpkg')
print(f"  ✓ {len(vicinais):,} vicinais carregadas")

# 2. CALCULAR ESTATÍSTICAS POR MUNICÍPIO
print("\n[2/5] Calculando estatísticas por município...")
stats_municipio = vicinais.groupby('municipio').agg({
    'osm_id': 'count',
    'comprimento_m': 'sum',
    'geometry': lambda x: x.unary_union.bounds  # bbox
}).rename(columns={'osm_id': 'segmentos', 'comprimento_m': 'extensao_m'})

stats_municipio['extensao_km'] = stats_municipio['extensao_m'] / 1000
stats_municipio = stats_municipio.reset_index()

print(f"  ✓ {len(stats_municipio)} municípios processados")

# 3. ESTATÍSTICAS GERAIS
print("\n[3/5] Calculando estatísticas gerais...")
stats_gerais = {
    'total_vicinais': int(len(vicinais)),
    'extensao_total_km': float(vicinais['comprimento_m'].sum() / 1000),
    'extensao_media_km': float(vicinais['comprimento_m'].mean() / 1000),
    'municipios_total': int(vicinais['municipio'].nunique()),
    
    # Por tipo
    'tipo_osm': vicinais.groupby('tipo_osm').agg({
        'osm_id': 'count',
        'comprimento_m': 'sum'
    }).reset_index().to_dict('records'),
    
    # Top 20 municípios
    'top_municipios': stats_municipio.nlargest(20, 'extensao_km')[
        ['municipio', 'segmentos', 'extensao_km']
    ].to_dict('records'),
    
    # Distribuição por faixas de extensão
    'faixas_extensao': []
}

# Faixas de extensão
faixas = [
    (0, 100, '0-100 km'),
    (100, 200, '100-200 km'),
    (200, 300, '200-300 km'),
    (300, 500, '300-500 km'),
    (500, 1000, '500-1000 km'),
    (1000, 99999, '> 1000 km')
]

for min_val, max_val, label in faixas:
    count = len(stats_municipio[
        (stats_municipio['extensao_km'] >= min_val) & 
        (stats_municipio['extensao_km'] < max_val)
    ])
    stats_gerais['faixas_extensao'].append({
        'label': label,
        'count': int(count)
    })

# 4. SALVAR JSON
print("\n[4/5] Salvando dados em JSON...")
with open('app_vicinais/data/stats.json', 'w', encoding='utf-8') as f:
    json.dump(stats_gerais, f, ensure_ascii=False, indent=2)
print("  ✓ app_vicinais/data/stats.json")

# Salvar dados por município
stats_municipio_dict = stats_municipio[['municipio', 'segmentos', 'extensao_km']].to_dict('records')
with open('app_vicinais/data/stats_municipios.json', 'w', encoding='utf-8') as f:
    json.dump(stats_municipio_dict, f, ensure_ascii=False, indent=2)
print("  ✓ app_vicinais/data/stats_municipios.json")

# 5. CRIAR MAPAS INTERATIVOS
print("\n[5/5] Criando mapas interativos...")

# Mapa 1: Visão geral (amostra de vicinais)
print("  Criando mapa 1: Visão geral...")
amostra = vicinais.sample(min(5000, len(vicinais)))  # Limitar para performance
centro = [-23.5, -48.0]  # Centro do SP

m1 = folium.Map(location=centro, zoom_start=7, tiles='OpenStreetMap')
for _, row in amostra.iterrows():
    coords = [(lat, lon) for lon, lat in row.geometry.coords]
    folium.PolyLine(
        coords,
        color='green',
        weight=2,
        opacity=0.6
    ).add_to(m1)

m1.save('app_vicinais/mapas/mapa_geral.html')
print("    ✓ app_vicinais/mapas/mapa_geral.html")

# Mapa 2: Top 10 municípios
print("  Criando mapa 2: Top 10 municípios...")
top10 = stats_municipio.nlargest(10, 'extensao_km')

m2 = folium.Map(location=centro, zoom_start=7)
for _, row in top10.iterrows():
    # Criar popup com informações
    popup_text = f"""
    <b>{row['municipio']}</b><br>
    Segmentos: {row['segmentos']:,}<br>
    Extensão: {row['extensao_km']:.1f} km
    """
    
    # Adicionar marcador no centro aproximado
    try:
        bounds = row['geometry']
        lat = (bounds[1] + bounds[3]) / 2
        lon = (bounds[0] + bounds[2]) / 2
        
        folium.CircleMarker(
            location=[lat, lon],
            radius=10,
            popup=folium.Popup(popup_text, max_width=200),
            color='darkgreen',
            fill=True,
            fillColor='green',
            fillOpacity=0.6
        ).add_to(m2)
    except:
        pass

m2.save('app_vicinais/mapas/mapa_top10.html')
print("    ✓ app_vicinais/mapas/mapa_top10.html")

print("\n" + "=" * 80)
print("GERAÇÃO CONCLUÍDA!")
print("=" * 80)
print("\nArquivos gerados:")
print("  - app_vicinais/data/stats.json")
print("  - app_vicinais/data/stats_municipios.json")
print("  - app_vicinais/mapas/mapa_geral.html")
print("  - app_vicinais/mapas/mapa_top10.html")
print("\nPróximo passo: Abra app_vicinais/index.html no navegador!")
print("=" * 80)
