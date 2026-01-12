#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Hierarquização da rede por sobreposição de rotas

Mapa de uso por segmento a partir de rotas (LineString):
- Lê `resultados/rede_vicinaisOSM_DER.gpkg` (linhas da rede)
- Lê `resultados/ROTAS_SP1.shp` (rotas)
- Reprojeta para métrico (EPSG:31983)
- Buffer nas rotas (corredor, ex: 25m)
- Spatial join para encontrar segmentos tocados pelas rotas
- Conta usos por segmento; opcionalmente pondera por distância da rota
- Normaliza 0–1 e classifica em faixas
- Salva GeoPackage com campos: `uso_contagem`, `uso_peso_dist`, `uso_norm`, `classe`

Uso:
  D:/ESTUDO_VICINAIS/.venv/Scripts/python.exe scripts/18_hierarquizar_rede.py --buffer-m 25 --limit-routes 1000
"""

from pathlib import Path
import argparse
import geopandas as gpd
import pandas as pd
from shapely.geometry import LineString
import fiona

BASE = Path(r"D:\ESTUDO_VICINAIS")
REDE_GPKG = BASE / "resultados" / "rede_vicinaisOSM_DER.gpkg"
ROTAS_SHP = BASE / "resultados" / "ROTAS_SP1.shp"
SAIDA_GPKG = BASE / "resultados" / "hierarquia_segmentos.gpkg"

def ler_rotas_flex(path: Path) -> gpd.GeoDataFrame:
    """Tenta ler rotas; se falhar, usa fiona manual e ignora linhas degeneradas (<2 pontos)."""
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

def classificar_norm(x: float) -> str:
    if x >= 0.8:
        return "A (muito alta)"
    if x >= 0.6:
        return "B (alta)"
    if x >= 0.4:
        return "C (média)"
    if x >= 0.2:
        return "D (baixa)"
    return "E (muito baixa)"

def main(buffer_m: float, limit_routes: int | None):
    # 1) Carregar rede (linhas)
    rede = gpd.read_file(REDE_GPKG)
    if rede.crs is None:
        rede = rede.set_crs("EPSG:4326")

    # Define ID de segmento
    if "seg_id" not in rede.columns:
        rede["seg_id"] = rede.index.astype(int)

    # 2) Carregar rotas
    rotas = ler_rotas_flex(ROTAS_SHP)
    if rotas.crs is None:
        rotas = rotas.set_crs("EPSG:4326")

    if limit_routes and limit_routes > 0:
        rotas = rotas.iloc[:limit_routes].copy()

    # 3) Reprojetar para métrico
    rede_m = rede.to_crs("EPSG:31983")
    rotas_m = rotas.to_crs("EPSG:31983")

    # 4) Buffer nas rotas
    rotas_buf = rotas_m.copy()
    rotas_buf["geometry"] = rotas_m.buffer(buffer_m)

    # 5) Spatial join (candidatos) + filtro por intersects
    # usa sindex para acelerar
    sjoined = gpd.sjoin(rede_m, rotas_buf, predicate="intersects")
    # manter apenas seg_id
    sjoined = sjoined[["seg_id"]].drop_duplicates()

    # 6) Contagem de uso
    uso = sjoined.groupby("seg_id").size().rename("uso_contagem").reset_index()

    # 7) Juntar na rede e calcular normalização
    rede_out = rede_m.merge(uso, on="seg_id", how="left")
    rede_out["uso_contagem"] = rede_out["uso_contagem"].fillna(0).astype(int)
    max_uso = rede_out["uso_contagem"].max()
    if max_uso > 0:
        rede_out["uso_norm"] = rede_out["uso_contagem"] / max_uso
    else:
        rede_out["uso_norm"] = 0.0
    rede_out["classe"] = rede_out["uso_norm"].apply(classificar_norm)

    # 8) Salvar saída (em métrico e também em 4326 para compatibilidade)
    rede_out_4326 = rede_out.to_crs("EPSG:4326")
    # salva na mesma camada (ou cria nova)
    layer_name = "hierarquia_segmentos"
    rede_out_4326.to_file(SAIDA_GPKG, layer=layer_name, driver="GPKG")

    # 9) Estatísticas
    total_segs = len(rede_out_4326)
    usados = (rede_out_4326["uso_contagem"] > 0).sum()
    print(f"Segmentos totais: {total_segs:,}")
    print(f"Segmentos usados por rotas: {usados:,} ({usados/total_segs*100:.1f}%)")
    print("Faixas de classe:")
    print(rede_out_4326["classe"].value_counts().to_string())
    print(f"\n✓ Salvo em: {SAIDA_GPKG} (camada '{layer_name}')")

if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Hierarquização da rede por sobreposição de rotas")
    ap.add_argument("--buffer-m", type=float, default=25.0, help="Tolerância do buffer ao redor das rotas (m)")
    ap.add_argument("--limit-routes", type=int, default=0, help="Limitar número de rotas para teste (0 = todas)")
    args = ap.parse_args()
    main(buffer_m=args.buffer_m, limit_routes=(args.limit_routes or None))