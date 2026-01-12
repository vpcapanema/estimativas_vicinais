#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script 04e: Processamento em Python/GeoPandas
Processa em memória, mais rápido para este volume

Autor: Sistema
Data: 12/01/2026
"""

import sys
from pathlib import Path
from sqlalchemy import create_engine
import geopandas as gpd
import pandas as pd

sys.path.append(str(Path(__file__).parent))
from config import DB_CONNECTION_STRING

OUTPUT_DIR = Path(__file__).parent.parent / "resultados"
OUTPUT_GPKG = OUTPUT_DIR / "vicinais_simples.gpkg"


def main():
    print("\n" + "="*70)
    print("PROCESSAMENTO EM PYTHON/GEOPANDAS")
    print("="*70)
    print("\n📋 Método: Spatial join em memória (mais rápido)")
    print()
    
    engine = create_engine(DB_CONNECTION_STRING)
    
    try:
        # 1. Carregar municípios SP
        print("1/5: Carregando municípios SP...")
        municipios = gpd.read_postgis(
            'SELECT "CD_MUN", "NM_MUN", geometry FROM municipios_sp',
            engine,
            geom_col='geometry'
        )
        bbox_sp = municipios.total_bounds
        print(f"  ✓ {len(municipios)} municípios")
        
        # 2. Carregar vias OSM dentro do bbox
        print("\n2/5: Carregando vias OSM de SP (~30s)...")
        query_osm = f"""
            SELECT osm_id, name, ref, highway, surface, way as geometry
            FROM planet_osm_roads
            WHERE 
                way && ST_MakeEnvelope({bbox_sp[0]}, {bbox_sp[1]}, {bbox_sp[2]}, {bbox_sp[3]}, 4326)
                AND highway IS NOT NULL
        """
        vias = gpd.read_postgis(query_osm, engine, geom_col='geometry')
        print(f"  ✓ {len(vias):,} vias carregadas")
        
        # 3. Carregar DER-SP
        print("\n3/5: Carregando malha DER-SP...")
        der = gpd.read_postgis(
            'SELECT gid, geometry FROM malha_rodoviaria_der_sp',
            engine,
            geom_col='geometry'
        )
        print(f"  ✓ {len(der)} rodovias")
        
        # 4. Processar exclusões
        print("\n4/5: Aplicando filtros (~30-60s)...")
        
        # Spatial join com DER (encontrar intersecções)
        print("  Excluindo sobreposições com DER-SP...")
        intersecoes_der = gpd.sjoin(
            vias[['osm_id', 'geometry']],
            der[['geometry']],
            how='inner',
            predicate='intersects'
        )
        ids_der = set(intersecoes_der['osm_id'].unique())
        print(f"    {len(ids_der):,} vias intersectam DER-SP")
        
        # Filtrar vias que NÃO intersectam DER
        vicinais = vias[~vias['osm_id'].isin(ids_der)].copy()
        print(f"    {len(vicinais):,} vias restantes")
        
        # Associar município
        print("  Associando municípios...")
        vicinais = gpd.sjoin(
            vicinais,
            municipios[['CD_MUN', 'NM_MUN', 'geometry']],
            how='left',
            predicate='intersects'
        )
        
        # Calcular comprimento
        vicinais['comprimento_m'] = vicinais.geometry.to_crs('EPSG:31983').length
        
        # Filtrar comprimento mínimo
        vicinais = vicinais[vicinais['comprimento_m'] >= 100].copy()
        
        # Renomear colunas
        vicinais = vicinais.rename(columns={
            'name': 'nome_via',
            'highway': 'tipo_osm',
            'surface': 'pavimento',
            'CD_MUN': 'codigo_ibge',
            'NM_MUN': 'municipio'
        })
        
        # Selecionar colunas finais
        vicinais = vicinais[[
            'osm_id', 'nome_via', 'ref', 'tipo_osm', 'pavimento',
            'comprimento_m', 'codigo_ibge', 'municipio', 'geometry'
        ]]
        
        # Stats
        total_km = vicinais['comprimento_m'].sum() / 1000
        mun_count = vicinais['codigo_ibge'].nunique()
        
        print("\n" + "="*70)
        print("✓ RESULTADO")
        print("="*70)
        print(f"  Segmentos:   {len(vicinais):>12,}")
        print(f"  Extensão:    {total_km:>12,.1f} km")
        print(f"  Municípios:  {mun_count:>12,}")
        
        # Top tipos
        print("\n📊 Top 5 tipos:")
        top = vicinais['tipo_osm'].value_counts().head()
        for tipo, count in top.items():
            print(f"  {tipo:20s} {count:>10,}")
        
        # 5. Exportar
        print(f"\n5/5: Exportando {OUTPUT_GPKG.name}...")
        OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
        vicinais.to_file(OUTPUT_GPKG, driver='GPKG', layer='vicinais_simples')
        
        size_mb = OUTPUT_GPKG.stat().st_size / (1024*1024)
        print(f"  ✓ Salvo ({size_mb:.1f} MB)")
        
        print("\n" + "="*70)
        print("✓ CONCLUÍDO!")
        print("="*70)
        print(f"\n📁 {OUTPUT_GPKG}")
        print("\n💡 Visualizar: Clique direito no arquivo → Open Preview")
        
    except Exception as e:
        print(f"\n✗ Erro: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
