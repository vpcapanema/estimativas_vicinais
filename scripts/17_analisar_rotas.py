#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ANÁLISE DO SHAPE DE ROTAS (ROTAS_SP1.shp)
"""

from pathlib import Path
import geopandas as gpd
import pandas as pd
from shapely.errors import GEOSException
from shapely.geometry import LineString
import fiona

print("="*70)
print("ANÁLISE DO ARQUIVO DE ROTAS")
print("="*70)

rotas_path = Path(r"D:\ESTUDO_VICINAIS\resultados\ROTAS_SP1.shp")

def ler_atributos(path: Path):
    try:
        gdf_attrs = gpd.read_file(path, ignore_geometry=True)
        print("\n1a. Atributos (sem geometria):")
        print(f"✓ Registros: {len(gdf_attrs):,}")
        print("✓ Colunas:", list(gdf_attrs.columns))
        print("✓ Tipos:")
        print(gdf_attrs.dtypes)
        print("✓ Amostra:")
        print(gdf_attrs.head().to_string())
    except Exception as e:
        print("\n1a. Falha ao ler atributos sem geometria:", e)

# Carregar
print(f"\n1. Carregando: {rotas_path}")
ler_atributos(rotas_path)

def ler_geometrias_fiona_manual(path: Path):
    try:
        with fiona.open(path) as src:
            crs = src.crs
            records = []
            for feat in src:
                props = feat.get("properties", {})
                geom = feat.get("geometry")
                ls = None
                if geom and geom.get("type") == "LineString":
                    coords = geom.get("coordinates", [])
                    if coords is not None and len(coords) >= 2:
                        try:
                            ls = LineString(coords)
                        except Exception:
                            ls = None
                # apenas adicionar se geometria válida
                if ls is not None:
                    props = dict(props)
                    props["geometry"] = ls
                    records.append(props)
            if not records:
                return None, None
            gdf_ok = gpd.GeoDataFrame(records, geometry="geometry", crs=crs)
            return gdf_ok, crs
    except Exception as e:
        print("Falha na leitura manual via fiona:", e)
        return None, None

# Tenta carregar com tratamento de erros e fallback
gdf = None
try:
    gdf = gpd.read_file(rotas_path)
except Exception as e:
    print("⚠ Falha na leitura direta:", e)
    print("Tentando leitura manual com fiona e filtragem de linhas degeneradas...")
    gdf, crs = ler_geometrias_fiona_manual(rotas_path)

if gdf is None:
    print("⚠ Não foi possível carregar geometrias válidas. Prosseguindo apenas com atributos.")
else:
    print(f"✓ Registros: {len(gdf):,}")
    print(f"✓ CRS: {gdf.crs}")

# Geometria
if gdf is not None:
    geom_types = gdf.geometry.geom_type.value_counts()
    print("\n2. Tipos de geometria:")
    print(geom_types.to_string())

# Comprimento (em metros, reprojeta para UTM 23S se possível)
if gdf is not None:
    try:
        gdf_m = gdf.to_crs("EPSG:31983")
        comp_m = gdf_m.length
        print("\n3. Estatísticas de comprimento:")
        print(f"   Total: {comp_m.sum()/1000:,.2f} km")
        print(f"   Médio: {comp_m.mean():,.2f} m")
        print(f"   Mín/Máx: {comp_m.min():,.2f} m / {comp_m.max():,.2f} m")
        gdf["comprimento_m"] = comp_m.to_numpy()
    except Exception as e:
        print("\n3. Estatísticas de comprimento:")
        print(f"   ⚠ Não foi possível calcular (CRS/geometria). Erro: {e}")

# Colunas e preenchimento
print("\n4. Colunas e preenchimento:")
alvo = None
if gdf is not None:
    alvo = gdf
else:
    try:
        alvo = gpd.read_file(rotas_path, ignore_geometry=True)
    except Exception:
        pass
if alvo is not None:
    for col in alvo.columns:
        if col == "geometry":
            continue
        not_null = alvo[col].notna().sum()
        pct = 100 * not_null / len(alvo)
        dtype = alvo[col].dtype
        print(f"  - {col}: {dtype}, preenchido: {not_null:,} ({pct:.1f}%)")
else:
    print("  ⚠ Não foi possível avaliar preenchimento das colunas.")

# Candidatos a ID de rota (alta unicidade)
print("\n5. Candidatos a identificador de rota:")
id_candidates = []
base = alvo if alvo is not None else gpd.read_file(rotas_path, ignore_geometry=True)
for col in base.columns:
    if col == "geometry":
        continue
    if pd.api.types.is_integer_dtype(base[col]) or pd.api.types.is_string_dtype(base[col]):
        nunique = base[col].nunique(dropna=True)
        ratio = nunique / len(base)
        if nunique > 10 and ratio > 0.5:
            id_candidates.append((col, nunique, ratio))

if id_candidates:
    for col, nunique, ratio in sorted(id_candidates, key=lambda x: -x[2]):
        print(f"  • {col}: {nunique:,} únicos ({ratio:.2f} da tabela)")
else:
    print("  ⚠ Nenhuma coluna com alta unicidade clara foi encontrada")

print("\n6. Multiplicidade por origin/dest e pares (origin,dest):")
try:
    counts_origin = base['origin'].value_counts()
    counts_dest = base['dest'].value_counts()
    dup_origin = (counts_origin > 1).sum()
    dup_dest = (counts_dest > 1).sum()
    max_origin = int(counts_origin.max())
    max_dest = int(counts_dest.max())
    counts_pair = base.groupby(['origin','dest']).size().reset_index(name='n')
    dup_pairs = int((counts_pair['n'] > 1).sum())
    max_pair = int(counts_pair['n'].max())
    print(f"  • origins únicos: {counts_origin.size:,} | com repetição: {dup_origin:,} | máx por origin: {max_origin:,}")
    print(f"  • dests únicos: {counts_dest.size:,} | com repetição: {dup_dest:,} | máx por dest: {max_dest:,}")
    print(f"  • pares (origin,dest) únicos: {len(counts_pair):,} | pares repetidos: {dup_pairs:,} | máx por par: {max_pair:,}")
    if dup_pairs > 0:
        print("  → Há pares repetidos; dissolver por (origin,dest) pode ser útil para análise macro.")
    else:
        print("  → Não há pares repetidos; dissolução por par não é necessária.")
except Exception as e:
    print("  ⚠ Não foi possível calcular multiplicidade:", e)

# Amostra
print("\n7. Amostra (5 primeiros registros):")
if alvo is not None:
    print(alvo.head().to_string())
else:
    print("  ⚠ Não foi possível obter amostra.")

# Sugestões preliminares de estrutura
print("\n" + "="*70)
print("SUGESTÕES PRELIMINARES")
print("="*70)
print("- Verificar se há uma coluna de ID de rota e de par OD")
print("- Confirmar se cada rota está como uma única LineString ou múltiplos segmentos")
print("- Se houver múltiplos segmentos por rota, considerar dissolver por ID de rota para análise macro")

print("\n" + "="*70)
print("✓ ANÁLISE CONCLUÍDA")
print("="*70)
