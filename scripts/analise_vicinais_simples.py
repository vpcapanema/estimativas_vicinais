"""
Análise crítica do arquivo vicinais_simples.gpkg
Avalia qualidade, cobertura e sugere melhorias
"""

import geopandas as gpd
import pandas as pd
from sqlalchemy import create_engine
import numpy as np

print("=" * 80)
print("ANÁLISE CRÍTICA: vicinais_simples.gpkg")
print("=" * 80)

# 1. CARREGAR DADOS
print("\n1. CARREGANDO DADOS...")
vicinais_simples = gpd.read_file('resultados/vicinais_simples.gpkg')
vicinais_original = gpd.read_file('resultados/vicinais_sp.gpkg')

print(f"   Vicinais SIMPLES: {len(vicinais_simples):,} registros")
print(f"   Vicinais ORIGINAL: {len(vicinais_original):,} registros")
print(f"   Diferença: {len(vicinais_simples) - len(vicinais_original):,} registros a mais")

print("\n   Colunas SIMPLES:", list(vicinais_simples.columns))
print("   Colunas ORIGINAL:", list(vicinais_original.columns))

# 2. COMPARAÇÃO DE METODOLOGIAS
print("\n2. COMPARAÇÃO DE METODOLOGIAS:")
print(f"   ORIGINAL: {len(vicinais_original):,} vicinais (5 filtros complexos)")
print(f"   SIMPLES:  {len(vicinais_simples):,} vicinais (2 filtros - DER + urbano)")
print(f"   Ganho:    {len(vicinais_simples) - len(vicinais_original):,} estradas a mais")

# 3. ANÁLISE POR TIPO DE VIA (highway)
print("\n3. DISTRIBUIÇÃO POR TIPO DE VIA (highway):")
print("\n   ABORDAGEM SIMPLES:")
tipos_simples = vicinais_simples['tipo_osm'].value_counts()
for tipo, count in tipos_simples.head(15).items():
    pct = count/len(vicinais_simples)*100
    print(f"   {tipo:25} {count:>7,} ({pct:>5.1f}%)")

if 'tipo_osm' in vicinais_original.columns:
    print("\n   ABORDAGEM ORIGINAL:")
    tipos_original = vicinais_original['tipo_osm'].value_counts()
    for tipo, count in tipos_original.head(15).items():
        pct = count/len(vicinais_original)*100
        print(f"   {tipo:25} {count:>7,} ({pct:>5.1f}%)")
elif 'highway' in vicinais_original.columns:
    print("\n   ABORDAGEM ORIGINAL (coluna 'highway'):")
    tipos_original = vicinais_original['highway'].value_counts()
    for tipo, count in tipos_original.head(15).items():
        pct = count/len(vicinais_original)*100
        print(f"   {tipo:25} {count:>7,} ({pct:>5.1f}%)")

# 4. ANÁLISE DE PAVIMENTAÇÃO
print("\n4. ANÁLISE DE PAVIMENTAÇÃO:")
print("\n   SIMPLES:")
pav_simples = vicinais_simples['pavimento'].value_counts()
for pav, count in pav_simples.head(10).items():
    pct = count/len(vicinais_simples)*100
    print(f"   {str(pav):25} {count:>7,} ({pct:>5.1f}%)")

if 'pavimento' in vicinais_original.columns:
    print("\n   ORIGINAL:")
    pav_original = vicinais_original['pavimento'].value_counts()
    for pav, count in pav_original.head(10).items():
        pct = count/len(vicinais_original)*100
        print(f"   {str(pav):25} {count:>7,} ({pct:>5.1f}%)")
elif 'surface' in vicinais_original.columns:
    print("\n   ORIGINAL (coluna 'surface'):")
    pav_original = vicinais_original['surface'].value_counts()
    for pav, count in pav_original.head(10).items():
        pct = count/len(vicinais_original)*100
        print(f"   {str(pav):25} {count:>7,} ({pct:>5.1f}%)")

# 5. ESTATÍSTICAS DE COMPRIMENTO
print("\n5. ESTATÍSTICAS DE COMPRIMENTO (km):")
print(f"\n   SIMPLES:")
print(f"   Total:      {vicinais_simples['comprimento_m'].sum()/1000:>10,.1f} km")
print(f"   Média:      {vicinais_simples['comprimento_m'].mean()/1000:>10,.2f} km")
print(f"   Mediana:    {vicinais_simples['comprimento_m'].median()/1000:>10,.2f} km")
print(f"   Mínimo:     {vicinais_simples['comprimento_m'].min()/1000:>10,.3f} km")
print(f"   Máximo:     {vicinais_simples['comprimento_m'].max()/1000:>10,.1f} km")

comp_col = 'comprimento_m' if 'comprimento_m' in vicinais_original.columns else 'length_m'
if comp_col in vicinais_original.columns:
    print(f"\n   ORIGINAL:")
    print(f"   Total:      {vicinais_original[comp_col].sum()/1000:>10,.1f} km")
    print(f"   Média:      {vicinais_original[comp_col].mean()/1000:>10,.2f} km")
    print(f"   Mediana:    {vicinais_original[comp_col].median()/1000:>10,.2f} km")
    print(f"   Mínimo:     {vicinais_original[comp_col].min()/1000:>10,.3f} km")
    print(f"   Máximo:     {vicinais_original[comp_col].max()/1000:>10,.1f} km")

# 6. TOP 20 MUNICÍPIOS
print("\n6. TOP 20 MUNICÍPIOS (por km de vicinais):")
mun_simples = vicinais_simples.groupby('municipio').agg({
    'comprimento_m': 'sum',
    'osm_id': 'count'
}).sort_values('comprimento_m', ascending=False)

print("\n   SIMPLES:")
for i, (mun, row) in enumerate(mun_simples.head(20).iterrows(), 1):
    km = row['comprimento_m']/1000
    count = row['osm_id']
    print(f"   {i:2}. {mun:30} {km:>8,.1f} km ({count:>5,} segmentos)")

# 7. VIAS COM REF (rodovias estaduais/federais que não deveriam estar)
print("\n7. POSSÍVEIS PROBLEMAS - VIAS COM REF (rodovias não deveriam estar):")
com_ref = vicinais_simples[vicinais_simples['ref'].notna()]
if len(com_ref) > 0:
    print(f"   ⚠️  {len(com_ref):,} vias com referência de rodovia encontradas!")
    print(f"   Total: {com_ref['comprimento_m'].sum()/1000:.1f} km")
    print("\n   Tipos de via com ref:")
    print(com_ref['tipo_osm'].value_counts())
    print("\n   Exemplos de ref:")
    print(com_ref['ref'].value_counts().head(20))
else:
    print("   ✅ Nenhuma via com ref encontrada")

# 8. VIAS CLASSIFICADAS COMO primary, secondary, tertiary (não deveriam estar)
print("\n8. POSSÍVEIS PROBLEMAS - VIAS DE HIERARQUIA ALTA:")
hierarquia_alta = vicinais_simples[vicinais_simples['tipo_osm'].isin([
    'primary', 'primary_link', 'secondary', 'secondary_link', 
    'tertiary', 'tertiary_link', 'trunk', 'trunk_link', 'motorway', 'motorway_link'
])]
if len(hierarquia_alta) > 0:
    print(f"   ⚠️  {len(hierarquia_alta):,} vias de hierarquia alta encontradas!")
    print(f"   Total: {hierarquia_alta['comprimento_m'].sum()/1000:.1f} km")
    print("\n   Distribuição:")
    print(hierarquia_alta['tipo_osm'].value_counts())
else:
    print("   ✅ Nenhuma via de hierarquia alta encontrada")

# 9. ANÁLISE DE SEGMENTOS CURTOS (possível fragmentação)
print("\n9. ANÁLISE DE SEGMENTOS CURTOS:")
curtos = vicinais_simples[vicinais_simples['comprimento_m'] < 200]
print(f"   Segmentos < 200m: {len(curtos):,} ({len(curtos)/len(vicinais_simples)*100:.1f}%)")
print(f"   Total: {curtos['comprimento_m'].sum()/1000:.1f} km")

muito_curtos = vicinais_simples[vicinais_simples['comprimento_m'] < 50]
print(f"\n   Segmentos < 50m: {len(muito_curtos):,} ({len(muito_curtos)/len(vicinais_simples)*100:.1f}%)")
print(f"   Total: {muito_curtos['comprimento_m'].sum()/1000:.1f} km")

print("\n" + "=" * 80)
print("RESUMO E RECOMENDAÇÕES:")
print("=" * 80)

print(f"""
✅ PONTOS POSITIVOS:
   • {len(vicinais_simples):,} estradas identificadas (+{len(vicinais_simples)-len(vicinais_original):,} vs original)
   • Metodologia mais simples e transparente
   • {vicinais_simples['comprimento_m'].sum()/1000:,.0f} km de extensão total
   • Captura mais vias rurais (unclassified, track)

⚠️  PROBLEMAS CRÍTICOS IDENTIFICADOS:
   • {len(com_ref):,} vias com referência de rodovia ({com_ref['comprimento_m'].sum()/1000:.0f} km) - DEVEM SER EXCLUÍDAS
   • {len(hierarquia_alta):,} vias de hierarquia alta ({hierarquia_alta['comprimento_m'].sum()/1000:.0f} km) - DEVEM SER EXCLUÍDAS
   • {len(curtos):,} segmentos < 200m ({curtos['comprimento_m'].sum()/1000:.0f} km) - possível fragmentação
   • 93.458 vias tipo 'service' (acesso a lotes, estacionamentos) - precisam filtro adicional
   • 10.365 'footway' (calçadas) e 7.269 'path' (trilhas) - NÃO SÃO VICINAIS

🔴 PRINCIPAIS CONTAMINAÇÕES:
   1. RODOVIAS OFICIAIS ({len(com_ref):,} vias com ref=SP-XXX, BR-XXX)
   2. VIAS URBANAS DE HIERARQUIA ALTA ({len(hierarquia_alta):,} primary/secondary/tertiary)
   3. AUTOESTRADAS (9.711 motorway + 8.552 motorway_link)
   4. VIAS DE SERVIÇO (93.458 service - muitos em áreas urbanas)
   5. CALÇADAS E TRILHAS (17.634 footway/path)

💡 MELHORIAS OBRIGATÓRIAS:
   1. ✅ Excluir TODAS vias com tag 'ref' (rodovias estaduais/federais)
   2. ✅ Excluir motorway, trunk, primary, secondary, tertiary (+ *_link)
   3. ✅ Excluir footway, path, cycleway, steps (não são vias para veículos)
   4. ✅ Filtrar 'service' mantendo apenas service=driveway fora de áreas urbanas
   5. ⚠️  Usar mancha urbana IBGE 2019 (mais preciso que ruas residenciais)
   6. ✅ Adicionar filtro comprimento mínimo >= 200m
   7. ✅ Aumentar buffer DER-SP para 200m (evitar duplicação)

🎯 PROPOSTA DE METODOLOGIA MELHORADA:
   
   INCLUIR APENAS:
   - highway IN ('unclassified', 'track', 'road')
   - ref IS NULL (sem sigla de rodovia)
   - comprimento >= 200m
   - Fora de mancha urbana IBGE 2019
   - Fora de buffer 200m da malha DER-SP
   
   RESULTADO ESPERADO:
   ~150.000 a 200.000 vicinais (entre as duas abordagens)
   ~180.000 km de extensão
   Maior precisão e menor contaminação

📊 COMPARAÇÃO FINAL:
   ORIGINAL:  125.944 vicinais, 166.428 km (muito restritivo)
   SIMPLES:   379.742 vicinais, 334.001 km (muita contaminação)
   MELHORADO: ~175.000 vicinais, ~200.000 km (IDEAL)
""")

print("\n" + "=" * 80)
print("FIM DA ANÁLISE")
print("=" * 80)
