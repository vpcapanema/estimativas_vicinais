"""
Filtrar vicinais_simples.gpkg aplicando apenas filtros básicos
Sem usar banco de dados
"""

import geopandas as gpd
import time

print("=" * 80)
print("FILTRAGEM DE VICINAIS - APENAS TIPO DE VIA")
print("=" * 80)

# 1. Carregar arquivo original
print("\n[1/3] Carregando vicinais_simples.gpkg...")
gdf = gpd.read_file('resultados/vicinais_simples.gpkg')
print(f"  Total original: {len(gdf):,} segmentos")
print(f"  Extensão: {gdf['comprimento_m'].sum()/1000:,.1f} km")

# 2. Aplicar filtros
print("\n[2/3] Aplicando filtros...")
print("  - highway IN ('unclassified', 'track', 'road')")
print("  - ref IS NULL (sem sigla de rodovia)")
print("  - comprimento >= 200m")

inicio = time.time()

gdf_filtrado = gdf[
    (gdf['tipo_osm'].isin(['unclassified', 'track', 'road'])) &
    (gdf['ref'].isna()) &
    (gdf['comprimento_m'] >= 200)
].copy()

tempo = time.time() - inicio
print(f"  ✓ Filtros aplicados em {tempo:.1f} segundos")

# 3. Estatísticas
print("\n[3/3] Estatísticas finais...")
print(f"\n  Total de vicinais: {len(gdf_filtrado):,}")
print(f"  Extensão total: {gdf_filtrado['comprimento_m'].sum()/1000:,.1f} km")
print(f"  Comprimento médio: {gdf_filtrado['comprimento_m'].mean()/1000:.2f} km")
print(f"  Municípios: {gdf_filtrado['municipio'].nunique():,}")

print("\n  Removidos:")
print(f"    {len(gdf) - len(gdf_filtrado):,} segmentos ({(len(gdf)-len(gdf_filtrado))/len(gdf)*100:.1f}%)")
print(f"    {(gdf['comprimento_m'].sum() - gdf_filtrado['comprimento_m'].sum())/1000:,.1f} km")

# Top 10 municípios
print("\n  Top 10 municípios:")
top_mun = gdf_filtrado.groupby('municipio').agg({
    'osm_id': 'count',
    'comprimento_m': 'sum'
}).sort_values('comprimento_m', ascending=False).head(10)

for i, (mun, row) in enumerate(top_mun.iterrows(), 1):
    print(f"    {i:2}. {mun:30} {row['osm_id']:>6,} segmentos - {row['comprimento_m']/1000:>8,.1f} km")

# Distribuição por tipo
print("\n  Distribuição por tipo:")
dist_tipo = gdf_filtrado.groupby('tipo_osm').agg({
    'osm_id': 'count',
    'comprimento_m': 'sum'
}).sort_values('osm_id', ascending=False)

for tipo, row in dist_tipo.iterrows():
    pct = row['osm_id']/len(gdf_filtrado)*100
    print(f"    {tipo:20} {row['osm_id']:>8,} ({pct:>5.1f}%) - {row['comprimento_m']/1000:>10,.1f} km")

# 4. Salvar
print("\n[4/4] Salvando resultado...")
output_file = 'resultados/vicinais_filtrado_tipo.gpkg'
gdf_filtrado.to_file(output_file, driver='GPKG')
print(f"  ✓ Arquivo salvo: {output_file}")

print("\n" + "=" * 80)
print("FILTRAGEM CONCLUÍDA!")
print("=" * 80)
print(f"\nArquivo gerado: {output_file}")
print(f"Total: {len(gdf_filtrado):,} vicinais ({gdf_filtrado['comprimento_m'].sum()/1000:,.1f} km)")
print("\nOBSERVAÇÃO: Esta versão NÃO exclui sobreposição com DER-SP")
print("Para excluir DER-SP, seria necessário processar no banco de dados")
print("=" * 80)
