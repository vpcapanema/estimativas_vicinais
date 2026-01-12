import geopandas as gpd
import pandas as pd

print("="*70)
print("ATRIBUTOS DO SHAPEFILE DE VICINAIS SP")
print("="*70)

# Carregar GeoPackage
gdf = gpd.read_file('D:/ESTUDO_VICINAIS/resultados/vicinais_sp.gpkg')

print(f"\nTotal de registros: {len(gdf):,}")
print(f"CRS: {gdf.crs}")

# Listar colunas e tipos
print(f"\n--- COLUNAS ({len(gdf.columns)}) ---")
for col in gdf.columns:
    if col != 'geometry':
        not_null = gdf[col].notna().sum()
        pct = (not_null / len(gdf)) * 100
        print(f"  {col}")
        print(f"    Tipo: {gdf[col].dtype}")
        print(f"    Preenchimento: {not_null:,} ({pct:.1f}%)")
        
        # Mostrar valores únicos se for categórico
        if gdf[col].dtype == 'object' and col not in ['name', 'ref']:
            unique_vals = gdf[col].dropna().unique()
            if len(unique_vals) <= 10:
                print(f"    Valores únicos: {list(unique_vals)}")

# Sample de dados
print(f"\n--- SAMPLE DE DADOS (3 primeiros registros) ---")
cols_display = ['osm_id', 'highway', 'name', 'surface', 'maxspeed', 'lanes', 'comprimento_m']
print(gdf[cols_display].head(3).to_string(index=False))

# Estatísticas
print(f"\n--- ESTATÍSTICAS DE COMPRIMENTO ---")
print(f"Extensão total: {gdf['comprimento_m'].sum()/1000:,.2f} km")
print(f"Comprimento médio: {gdf['comprimento_m'].mean():,.2f} m")
print(f"Comprimento mínimo: {gdf['comprimento_m'].min():,.2f} m")
print(f"Comprimento máximo: {gdf['comprimento_m'].max():,.2f} m")

# Distribuições
print(f"\n--- DISTRIBUIÇÃO POR HIGHWAY TYPE ---")
print(gdf['highway'].value_counts())

print(f"\n--- DISTRIBUIÇÃO POR SURFACE (Top 10) ---")
surface_counts = gdf['surface'].value_counts().head(10)
for surf, count in surface_counts.items():
    pct = (count / len(gdf)) * 100
    print(f"  {surf}: {count:,} ({pct:.1f}%)")

print(f"\n--- DISTRIBUIÇÃO POR MAXSPEED (Top 10) ---")
maxspeed_counts = gdf['maxspeed'].value_counts().head(10)
for speed, count in maxspeed_counts.items():
    pct = (count / len(gdf)) * 100
    print(f"  {speed}: {count:,} ({pct:.1f}%)")

print(f"\n--- DISTRIBUIÇÃO POR LANES ---")
lanes_counts = gdf['lanes'].value_counts().sort_index()
for lane, count in lanes_counts.items():
    pct = (count / len(gdf)) * 100
    print(f"  {lane} faixas: {count:,} ({pct:.1f}%)")

print(f"\n--- ONEWAY (SENTIDO ÚNICO) ---")
oneway_counts = gdf['oneway'].value_counts()
for ow, count in oneway_counts.items():
    pct = (count / len(gdf)) * 100
    print(f"  {ow}: {count:,} ({pct:.1f}%)")

print("\n" + "="*70)
