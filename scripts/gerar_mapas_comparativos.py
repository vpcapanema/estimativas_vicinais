"""
Script para gerar mapas comparativos das três bases de vicinais
mais malha DER-SP e manchas urbanas IBGE
"""

import geopandas as gpd
import folium
from folium import plugins
import json
from pathlib import Path

# Diretórios
BASE_DIR = Path(__file__).parent.parent
RESULTADOS = BASE_DIR / "resultados"
DADOS = BASE_DIR / "dados"
APP_MAPAS = BASE_DIR / "app_vicinais" / "mapas"

print("🗺️ Gerando mapas comparativos...")

# ============================================================================
# CARREGAR DADOS
# ============================================================================

print("\n📂 Carregando bases de dados...")

# Base 1: Metodologia Original (5 filtros)
print("  - Carregando base metodologia original...")
try:
    base1 = gpd.read_file(RESULTADOS / "vicinais_sp.gpkg")
    print(f"    ✓ Base 1 (Metodologia Original): {len(base1):,} vicinais, {base1.geometry.length.sum()/1000:.1f} km")
except Exception as e:
    print(f"    ✗ Base 1 não encontrada: {e}")
    base1 = None

# Base 2: Metodologia Simples (apenas buffer DER)
print("  - Carregando base metodologia simples...")
try:
    base2 = gpd.read_file(RESULTADOS / "vicinais_simples.gpkg")
    print(f"    ✓ Base 2 (Metodologia Simples): {len(base2):,} vicinais, {base2.geometry.length.sum()/1000:.1f} km")
except Exception as e:
    print(f"    ✗ Base 2 não encontrada: {e}")
    base2 = None

# Base 3: Metodologia Filtrada por Tipo (filtro highway)
print("  - Carregando base filtrada por tipo...")
base3 = gpd.read_file(RESULTADOS / "vicinais_filtrado_tipo.gpkg")
print(f"    ✓ Base 3 (Filtrada por Tipo): {len(base3):,} vicinais, {base3.geometry.length.sum()/1000:.1f} km")

# Malha DER-SP
print("  - Carregando malha DER-SP...")
try:
    # Tentar diferentes localizações possíveis
    possibilidades_der = [
        DADOS / "der" / "SP_ROTAS_2025.shp",
        DADOS / "der" / "MALHA_RODOVIARIA" / "MALHA_OUT.shp",
        DADOS / "der" / "malha_der.shp"
    ]
    
    der = None
    for caminho in possibilidades_der:
        if caminho.exists():
            der = gpd.read_file(caminho)
            print(f"    ✓ Malha DER-SP: {len(der):,} trechos")
            break
    
    if der is None:
        print(f"    ⚠️ Malha DER não encontrada")
except Exception as e:
    print(f"    ✗ Malha DER não carregada: {e}")
    der = None

# Manchas Urbanas IBGE
print("  - Carregando manchas urbanas IBGE...")
try:
    # Tentar diferentes localizações possíveis
    possibilidades = [
        DADOS / "IBGE" / "AreasUrbanizadas2019" / "AreasUrbanizadas2019.shp",
        DADOS / "AreasUrbanizadas2019" / "AreasUrbanizadas2019.shp",
        DADOS / "areas_urbanizadas.shp"
    ]
    
    manchas = None
    for caminho in possibilidades:
        if caminho.exists():
            manchas = gpd.read_file(caminho)
            # Filtrar apenas SP
            if 'SIGLA_UF' in manchas.columns:
                manchas = manchas[manchas['SIGLA_UF'] == 'SP']
            print(f"    ✓ Manchas Urbanas: {len(manchas):,} polígonos")
            break
    
    if manchas is None:
        print(f"    ⚠️ Manchas urbanas não encontradas. Buscando em: {DADOS}")
except Exception as e:
    print(f"    ✗ Manchas urbanas não carregadas: {e}")
    manchas = None

# ============================================================================
# MAPA 1: COMPARATIVO DAS TRÊS BASES DE VICINAIS
# ============================================================================

print("\n🗺️ Gerando Mapa 1: Comparativo das Três Bases...")

# Centro do Estado de SP
center_lat = -22.5
center_lon = -48.5

# Criar mapa base
mapa_comparativo = folium.Map(
    location=[center_lat, center_lon],
    zoom_start=7,
    tiles='CartoDB positron'
)

# Adicionar controle de camadas
feature_groups = {}

# BASE 1: Metodologia Original (Azul)
if base1 is not None:
    print("  - Adicionando Base 1 (Metodologia Original)...")
    fg_base1 = folium.FeatureGroup(name='Base 1: Metodologia Original (5 filtros)', show=False)
    
    # Amostra de 2000 vicinais
    sample1 = base1.sample(min(2000, len(base1)))
    sample1_wgs84 = sample1.to_crs('EPSG:4326')
    
    for idx, row in sample1_wgs84.iterrows():
        geom = row.geometry
        
        # Tratar MultiLineString e LineString
        if geom.geom_type == 'MultiLineString':
            for line in geom.geoms:
                folium.PolyLine(
                    locations=[(coord[1], coord[0]) for coord in line.coords],
                    color='#2196F3',
                    weight=2,
                    opacity=0.7,
                    popup=f"Base 1 - {row.get('highway', 'N/A')}"
                ).add_to(fg_base1)
        else:
            folium.PolyLine(
                locations=[(coord[1], coord[0]) for coord in geom.coords],
                color='#2196F3',
                weight=2,
                opacity=0.7,
                popup=f"Base 1 - {row.get('highway', 'N/A')}"
            ).add_to(fg_base1)
    
    fg_base1.add_to(mapa_comparativo)
    print(f"    ✓ {len(sample1):,} vicinais adicionadas")

# BASE 2: Metodologia Simples (Laranja)
if base2 is not None:
    print("  - Adicionando Base 2 (Metodologia Simples)...")
    fg_base2 = folium.FeatureGroup(name='Base 2: Metodologia Simples (buffer DER)', show=False)
    
    # Amostra de 2000 vicinais
    sample2 = base2.sample(min(2000, len(base2)))
    sample2_wgs84 = sample2.to_crs('EPSG:4326')
    
    for idx, row in sample2_wgs84.iterrows():
        geom = row.geometry
        
        # Tratar MultiLineString e LineString
        if geom.geom_type == 'MultiLineString':
            for line in geom.geoms:
                folium.PolyLine(
                    locations=[(coord[1], coord[0]) for coord in line.coords],
                    color='#FF9800',
                    weight=2,
                    opacity=0.7,
                    popup=f"Base 2 - {row.get('highway', 'N/A')}"
                ).add_to(fg_base2)
        else:
            folium.PolyLine(
                locations=[(coord[1], coord[0]) for coord in geom.coords],
                color='#FF9800',
                weight=2,
                opacity=0.7,
                popup=f"Base 2 - {row.get('highway', 'N/A')}"
            ).add_to(fg_base2)
    
    fg_base2.add_to(mapa_comparativo)
    print(f"    ✓ {len(sample2):,} vicinais adicionadas")

# BASE 3: Filtrada por Tipo (Verde - ATIVA POR PADRÃO)
print("  - Adicionando Base 3 (Filtrada por Tipo)...")
fg_base3 = folium.FeatureGroup(name='Base 3: Filtrada por Tipo (highway)', show=True)

# Amostra de 3000 vicinais
sample3 = base3.sample(min(3000, len(base3)))
sample3_wgs84 = sample3.to_crs('EPSG:4326')

for idx, row in sample3_wgs84.iterrows():
    geom = row.geometry
    
    # Tratar MultiLineString e LineString
    if geom.geom_type == 'MultiLineString':
        for line in geom.geoms:
            folium.PolyLine(
                locations=[(coord[1], coord[0]) for coord in line.coords],
                color='#4CAF50',
                weight=2,
                opacity=0.7,
                popup=f"Base 3 - {row.get('tipo_osm', 'N/A')}"
            ).add_to(fg_base3)
    else:
        folium.PolyLine(
            locations=[(coord[1], coord[0]) for coord in geom.coords],
            color='#4CAF50',
            weight=2,
            opacity=0.7,
            popup=f"Base 3 - {row.get('tipo_osm', 'N/A')}"
        ).add_to(fg_base3)

fg_base3.add_to(mapa_comparativo)
print(f"    ✓ {len(sample3):,} vicinais adicionadas")

# Adicionar controle de camadas
folium.LayerControl(collapsed=False).add_to(mapa_comparativo)

# Salvar
arquivo_comparativo = APP_MAPAS / "mapa_comparativo_bases.html"
mapa_comparativo.save(str(arquivo_comparativo))
print(f"✅ Mapa comparativo salvo: {arquivo_comparativo}")

# ============================================================================
# MAPA 2: MALHA DER-SP
# ============================================================================

print("\n🗺️ Gerando Mapa 2: Malha DER-SP...")

mapa_der = folium.Map(
    location=[center_lat, center_lon],
    zoom_start=7,
    tiles='CartoDB positron'
)

if der is not None:
    print("  - Adicionando malha DER-SP...")
    
    # Converter para WGS84
    der_wgs84 = der.to_crs('EPSG:4326')
    
    # Adicionar rodovias
    for idx, row in der_wgs84.iterrows():
        nome_rota = row.get('NM_TIPO_SI', row.get('ROTA', 'Rodovia'))
        geom = row.geometry
        
        # Tratar MultiLineString e LineString
        if geom.geom_type == 'MultiLineString':
            for line in geom.geoms:
                folium.PolyLine(
                    locations=[(coord[1], coord[0]) for coord in line.coords],
                    color='#D32F2F',
                    weight=3,
                    opacity=0.8,
                    popup=f"DER-SP: {nome_rota}"
                ).add_to(mapa_der)
        else:
            folium.PolyLine(
                locations=[(coord[1], coord[0]) for coord in geom.coords],
                color='#D32F2F',
                weight=3,
                opacity=0.8,
                popup=f"DER-SP: {nome_rota}"
            ).add_to(mapa_der)
    
    print(f"    ✓ {len(der_wgs84):,} trechos adicionados")

# Salvar
arquivo_der = APP_MAPAS / "mapa_malha_der.html"
mapa_der.save(str(arquivo_der))
print(f"✅ Mapa DER-SP salvo: {arquivo_der}")

# ============================================================================
# MAPA 3: MANCHAS URBANAS IBGE
# ============================================================================

print("\n🗺️ Gerando Mapa 3: Manchas Urbanas IBGE...")

mapa_urbanas = folium.Map(
    location=[center_lat, center_lon],
    zoom_start=7,
    tiles='CartoDB positron'
)

if manchas is not None:
    print("  - Adicionando manchas urbanas...")
    
    # Converter para WGS84
    manchas_wgs84 = manchas.to_crs('EPSG:4326')
    
    # Adicionar polígonos
    for idx, row in manchas_wgs84.iterrows():
        nome_cidade = row.get('NM_MUN', row.get('NOME', 'Área Urbana'))
        
        folium.GeoJson(
            row.geometry,
            style_function=lambda x: {
                'fillColor': '#FFC107',
                'color': '#F57C00',
                'weight': 1,
                'fillOpacity': 0.4
            },
            popup=f"Mancha Urbana: {nome_cidade}"
        ).add_to(mapa_urbanas)
    
    print(f"    ✓ {len(manchas_wgs84):,} manchas adicionadas")
else:
    print("  ⚠️ Manchas urbanas não disponíveis")

# Salvar
arquivo_urbanas = APP_MAPAS / "mapa_manchas_urbanas.html"
mapa_urbanas.save(str(arquivo_urbanas))
print(f"✅ Mapa manchas urbanas salvo: {arquivo_urbanas}")

# ============================================================================
# MAPA 4: MAPA COMPLETO (TODAS AS CAMADAS)
# ============================================================================

print("\n🗺️ Gerando Mapa 4: Visão Integrada (Todas as Camadas)...")

mapa_completo = folium.Map(
    location=[center_lat, center_lon],
    zoom_start=7,
    tiles='CartoDB positron'
)

# Camada: Manchas Urbanas (fundo)
if manchas is not None:
    fg_manchas = folium.FeatureGroup(name='Manchas Urbanas IBGE 2019', show=True)
    manchas_sample = manchas_wgs84.sample(min(200, len(manchas_wgs84)))
    
    for idx, row in manchas_sample.iterrows():
        folium.GeoJson(
            row.geometry,
            style_function=lambda x: {
                'fillColor': '#FFC107',
                'color': '#F57C00',
                'weight': 1,
                'fillOpacity': 0.3
            }
        ).add_to(fg_manchas)
    
    fg_manchas.add_to(mapa_completo)
    print(f"    ✓ Manchas urbanas adicionadas")

# Camada: Malha DER-SP
if der is not None:
    fg_der = folium.FeatureGroup(name='Malha DER-SP (Rodovias Estaduais)', show=True)
    
    for idx, row in der_wgs84.iterrows():
        geom = row.geometry
        
        if geom.geom_type == 'MultiLineString':
            for line in geom.geoms:
                folium.PolyLine(
                    locations=[(coord[1], coord[0]) for coord in line.coords],
                    color='#D32F2F',
                    weight=3,
                    opacity=0.8
                ).add_to(fg_der)
        else:
            folium.PolyLine(
                locations=[(coord[1], coord[0]) for coord in geom.coords],
                color='#D32F2F',
                weight=3,
                opacity=0.8
            ).add_to(fg_der)
    
    fg_der.add_to(mapa_completo)
    print(f"    ✓ Malha DER-SP adicionada")

# Camada: Vicinais Base 3 (principal)
fg_vicinais = folium.FeatureGroup(name='Vicinais (Base Final)', show=True)

for idx, row in sample3_wgs84.iterrows():
    geom = row.geometry
    
    if geom.geom_type == 'MultiLineString':
        for line in geom.geoms:
            folium.PolyLine(
                locations=[(coord[1], coord[0]) for coord in line.coords],
                color='#4CAF50',
                weight=2,
                opacity=0.7
            ).add_to(fg_vicinais)
    else:
        folium.PolyLine(
            locations=[(coord[1], coord[0]) for coord in geom.coords],
            color='#4CAF50',
            weight=2,
            opacity=0.7
        ).add_to(fg_vicinais)

fg_vicinais.add_to(mapa_completo)
print(f"    ✓ Vicinais adicionadas")

# Adicionar controle de camadas
folium.LayerControl(collapsed=False).add_to(mapa_completo)

# Salvar
arquivo_completo = APP_MAPAS / "mapa_visao_integrada.html"
mapa_completo.save(str(arquivo_completo))
print(f"✅ Mapa integrado salvo: {arquivo_completo}")

# ============================================================================
# GERAR ESTATÍSTICAS COMPARATIVAS
# ============================================================================

print("\n📊 Gerando estatísticas comparativas...")

stats_comparativas = {
    "base1_original": {
        "nome": "Metodologia Original (5 filtros)",
        "segmentos": int(len(base1)) if base1 is not None else 0,
        "extensao_km": float(base1.geometry.length.sum() / 1000) if base1 is not None else 0,
        "descricao": "5 filtros: tipo highway, exclusão ref, buffer DER, manchas urbanas, comprimento mínimo"
    },
    "base2_simples": {
        "nome": "Metodologia Simples (buffer DER)",
        "segmentos": int(len(base2)) if base2 is not None else 0,
        "extensao_km": float(base2.geometry.length.sum() / 1000) if base2 is not None else 0,
        "descricao": "Apenas exclusão por buffer DER-SP (200m)"
    },
    "base3_tipo": {
        "nome": "Filtrada por Tipo (highway)",
        "segmentos": int(len(base3)),
        "extensao_km": float(base3.geometry.length.sum() / 1000),
        "descricao": "Filtros: highway (unclassified/track), ref IS NULL, comprimento >= 200m"
    },
    "der_sp": {
        "nome": "Malha DER-SP",
        "trechos": int(len(der)) if der is not None else 0,
        "extensao_km": float(der.geometry.length.sum() / 1000) if der is not None else 0
    },
    "manchas_urbanas": {
        "nome": "Manchas Urbanas IBGE 2019",
        "poligonos": int(len(manchas)) if manchas is not None else 0,
        "area_km2": float(manchas.geometry.area.sum() / 1_000_000) if manchas is not None else 0
    }
}

# Salvar estatísticas
arquivo_stats = BASE_DIR / "app_vicinais" / "data" / "stats_comparativas.json"
with open(arquivo_stats, 'w', encoding='utf-8') as f:
    json.dump(stats_comparativas, f, ensure_ascii=False, indent=2)

print(f"✅ Estatísticas comparativas salvas: {arquivo_stats}")

print("\n" + "="*70)
print("✅ TODOS OS MAPAS COMPARATIVOS FORAM GERADOS COM SUCESSO!")
print("="*70)
print("\nArquivos gerados:")
print(f"  1. {arquivo_comparativo}")
print(f"  2. {arquivo_der}")
print(f"  3. {arquivo_urbanas}")
print(f"  4. {arquivo_completo}")
print(f"  5. {arquivo_stats}")
print("\n📍 Próximo passo: Atualizar página resultados.html para exibir estes mapas")
