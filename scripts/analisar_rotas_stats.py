#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Análise estatística das rotas calculadas
"""
import geopandas as gpd
import pandas as pd

print("=" * 60)
print("ESTATÍSTICAS DAS ROTAS CALCULADAS")
print("=" * 60)

# Carregar rotas (apenas atributos)
rotas = gpd.read_file(r'D:\ESTUDO_VICINAIS\resultados\ROTAS_SP1.shp', ignore_geometry=True)

print(f'\nNúmero de rotas: {len(rotas):,}')
print(f'Colunas: {list(rotas.columns)}')

# Estatísticas de distância
if 'travel_dis' in rotas.columns:
    dist = rotas['travel_dis']
    print(f'\n--- DISTÂNCIA (km) ---')
    print(f'Total: {dist.sum():,.2f} km')
    print(f'Média: {dist.mean():,.2f} km')
    print(f'Mediana: {dist.median():,.2f} km')
    print(f'Mínimo: {dist.min():,.2f} km')
    print(f'Máximo: {dist.max():,.2f} km')
    print(f'Desvio padrão: {dist.std():,.2f} km')

# Estatísticas de tempo
if 'travel_tim' in rotas.columns:
    tempo = rotas['travel_tim']
    print(f'\n--- TEMPO DE VIAGEM (horas) ---')
    print(f'Total: {tempo.sum():,.2f} h')
    print(f'Média: {tempo.mean():,.2f} h ({tempo.mean()*60:,.1f} min)')
    print(f'Mediana: {tempo.median():,.2f} h')
    print(f'Mínimo: {tempo.min():,.2f} h')
    print(f'Máximo: {tempo.max():,.2f} h')

# Origens e destinos únicos
if 'origin' in rotas.columns:
    print(f'\n--- ORIGENS E DESTINOS ---')
    print(f'Origens únicas: {rotas["origin"].nunique():,}')
    
if 'dest' in rotas.columns:
    print(f'Destinos únicos: {rotas["dest"].nunique():,}')

# Amostra
print(f'\n--- AMOSTRA (10 primeiras rotas) ---')
cols_show = [c for c in ['origin', 'dest', 'travel_dis', 'travel_tim'] if c in rotas.columns]
print(rotas[cols_show].head(10).to_string())

# Carregar hierarquia se existir
hierarquia_path = r'D:\ESTUDO_VICINAIS\resultados\hierarquia_rotas.gpkg'
try:
    hier = gpd.read_file(hierarquia_path, ignore_geometry=True)
    print(f'\n--- HIERARQUIZAÇÃO DAS ROTAS ---')
    print(f'Rotas classificadas: {len(hier):,}')
    if 'classe' in hier.columns:
        print('\nDistribuição por classe:')
        print(hier['classe'].value_counts().to_string())
except:
    print('\n[Hierarquia não disponível]')

print("\n" + "=" * 60)
