#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Hierarquização das rotas existentes (sem comparar com rede)

- Lê `resultados/ROTAS_SP1.shp`
- Reprojeta para métrico (EPSG:31983) e calcula `length_m` se necessário
- Usa atributos disponíveis (`travel_dis` [km], `travel_tim` [h])
- Normaliza por min-max e calcula `score = w_len*len_norm + w_time*time_norm`
- Classifica em 5 faixas (A–E) por quantis
- Salva GeoPackage com campos: `length_m`, `score`, `classe`

Uso:
  D:/ESTUDO_VICINAIS/.venv/Scripts/python.exe scripts/19_hierarquizar_rotas.py --w-length 0.7 --w-time 0.3
"""

from pathlib import Path
import argparse
import geopandas as gpd
import pandas as pd
from shapely.geometry import LineString
import fiona

BASE = Path(r"D:\ESTUDO_VICINAIS")
ROTAS_SHP = BASE / "resultados" / "ROTAS_SP1.shp"
SAIDA_GPKG = BASE / "resultados" / "hierarquia_rotas.gpkg"

def ler_rotas_flex(path: Path) -> gpd.GeoDataFrame:
    try:
        gdf = gpd.read_file(path)
        return gdf
    except Exception:
        records = []
        with fiona.open(path) as src:
            crs = src.crs
            for feat in src:
                props = dict(feat.get("properties", {}))
                geom = feat.get("geometry")
                if geom and geom.get("type") == "LineString":
                    coords = geom.get("coordinates", [])
                    if coords is not None and len(coords) >= 2:
                        try:
                            props["geometry"] = LineString(coords)
                            records.append(props)
                        except Exception:
                            pass
        if not records:
            raise RuntimeError("Nenhuma rota válida encontrada.")
        return gpd.GeoDataFrame(records, geometry="geometry", crs=crs)

def minmax(series: pd.Series) -> pd.Series:
    s = series.astype(float)
    mn = s.min()
    mx = s.max()
    if pd.isna(mn) or pd.isna(mx) or mx == mn:
        return pd.Series(0.0, index=s.index)
    return (s - mn) / (mx - mn)

def main(w_length: float, w_time: float):
    # 1) Carregar rotas
    rotas = ler_rotas_flex(ROTAS_SHP)
    if rotas.crs is None:
        rotas = rotas.set_crs("EPSG:4326")

    # 2) Métrico e length_m
    rotas_m = rotas.to_crs("EPSG:31983")
    rotas_m["length_m"] = rotas_m.length

    # 3) Preparar variáveis
    # travel_dis em km; se ausente, derivar de length_m
    if "travel_dis" not in rotas_m.columns:
        rotas_m["travel_dis"] = rotas_m["length_m"] / 1000.0
    # travel_tim em horas; se ausente, zerar
    if "travel_tim" not in rotas_m.columns:
        rotas_m["travel_tim"] = 0.0

    len_norm = minmax(rotas_m["length_m"])  # quanto maior o comprimento, maior a importância
    time_norm = minmax(rotas_m["travel_tim"])  # quanto maior o tempo, maior a importância

    # 4) Score e classificação
    w_sum = w_length + w_time
    if w_sum == 0:
        w_length, w_time = 1.0, 0.0
        w_sum = 1.0
    rotas_m["score"] = (w_length * len_norm + w_time * time_norm) / w_sum

    # Classificação por quantis (5 classes)
    try:
        rotas_m["classe"] = pd.qcut(rotas_m["score"], q=5, labels=["E (muito baixa)", "D (baixa)", "C (média)", "B (alta)", "A (muito alta)"])
    except Exception:
        # Se todos iguais, colocar tudo como E
        rotas_m["classe"] = "E (muito baixa)"

    # 5) Salvar em 4326
    rotas_out = rotas_m.to_crs("EPSG:4326")
    layer_name = "hierarquia_rotas"
    rotas_out[["origin", "dest", "travel_dis", "travel_tim", "length_m", "score", "classe", "geometry"]].to_file(SAIDA_GPKG, layer=layer_name, driver="GPKG")

    # 6) Estatísticas
    print(f"Rotas: {len(rotas_out):,}")
    print("Classes:")
    print(rotas_out["classe"].value_counts().to_string())
    print(f"\n✓ Salvo em: {SAIDA_GPKG} (camada '{layer_name}')")

if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Hierarquização das rotas existentes")
    ap.add_argument("--w-length", type=float, default=0.7, help="Peso de comprimento da rota")
    ap.add_argument("--w-time", type=float, default=0.3, help="Peso de tempo da rota")
    args = ap.parse_args()
    main(w_length=args.w_length, w_time=args.w_time)