"""
Lista todos os valores possíveis de tipo_osm (highway) no arquivo vicinais_simples.gpkg
"""
import geopandas as gpd

print("=" * 100)
print("TODOS OS VALORES DE tipo_osm (highway) NO ARQUIVO vicinais_simples.gpkg")
print("=" * 100)

gdf = gpd.read_file('resultados/vicinais_simples.gpkg')

valores = gdf['tipo_osm'].value_counts()
print(f'\nTotal de tipos diferentes: {len(valores)}\n')
print(f"{'TIPO':30} {'QUANTIDADE':>12} {'%':>6} {'KM TOTAL':>15}")
print("-" * 100)

for tipo, count in valores.items():
    km = gdf[gdf['tipo_osm']==tipo]['comprimento_m'].sum()/1000
    pct = count/len(gdf)*100
    print(f'{tipo:30} {count:>12,} {pct:>5.1f}% {km:>15,.1f}')

print("-" * 100)
print(f'{"TOTAL":30} {len(gdf):>12,} {100.0:>5.1f}% {gdf["comprimento_m"].sum()/1000:>15,.1f}')

print("\n" + "=" * 100)
print("CLASSIFICAÇÃO POR CATEGORIA")
print("=" * 100)

# Categorizar os tipos
categorias = {
    'RODOVIAS (EXCLUIR)': ['motorway', 'motorway_link', 'trunk', 'trunk_link', 
                            'primary', 'primary_link', 'secondary', 'secondary_link', 
                            'tertiary', 'tertiary_link'],
    
    'VICINAIS (MANTER)': ['unclassified', 'track', 'road'],
    
    'PEDESTRE (EXCLUIR)': ['footway', 'path', 'steps', 'pedestrian', 'cycleway', 
                           'bridleway'],
    
    'SERVIÇO (FILTRAR)': ['service', 'services', 'rest_area'],
    
    'OUTROS (AVALIAR)': []
}

# Classificar cada tipo
for tipo in valores.index:
    encontrado = False
    for cat in categorias:
        if tipo in categorias[cat]:
            encontrado = True
            break
    if not encontrado:
        categorias['OUTROS (AVALIAR)'].append(tipo)

# Exibir por categoria
for categoria, tipos in categorias.items():
    tipos_presentes = [t for t in tipos if t in valores.index]
    if tipos_presentes:
        total_cat = sum(valores[t] for t in tipos_presentes)
        km_cat = sum(gdf[gdf['tipo_osm']==t]['comprimento_m'].sum() for t in tipos_presentes)/1000
        pct_cat = total_cat/len(gdf)*100
        
        print(f"\n{categoria}:")
        print(f"  Total: {total_cat:,} segmentos ({pct_cat:.1f}%) - {km_cat:,.1f} km")
        print(f"  Tipos:")
        for tipo in tipos_presentes:
            count = valores[tipo]
            km = gdf[gdf['tipo_osm']==tipo]['comprimento_m'].sum()/1000
            pct = count/len(gdf)*100
            print(f"    - {tipo:25} {count:>8,} ({pct:>5.1f}%) - {km:>10,.1f} km")

print("\n" + "=" * 100)
print("RECOMENDAÇÃO:")
print("=" * 100)
print("""
INCLUIR APENAS:
  highway IN ('unclassified', 'track', 'road')
  
EXCLUIR:
  - Rodovias: motorway, trunk, primary, secondary, tertiary (+ *_link)
  - Pedestres: footway, path, steps, cycleway, pedestrian
  - Serviço: service (filtrar melhor - manter apenas rural)
  - Construção: construction, proposed
  - Outros: platform, bus_stop, turning_circle, etc.
""")
