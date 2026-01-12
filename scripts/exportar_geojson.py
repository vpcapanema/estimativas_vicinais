"""
Exporta as bases de vicinais para GeoJSON sem simplificação
Para servir mapas Leaflet com arquivos leves
"""

import geopandas as gpd
import json
from pathlib import Path

def exportar_para_geojson():
    """Exporta as 3 bases para GeoJSON"""
    
    # Diretórios
    resultados_dir = Path("resultados")
    geojson_dir = Path("app_vicinais/data/geojson")
    geojson_dir.mkdir(parents=True, exist_ok=True)
    
    print("🗺️ Exportando bases para GeoJSON...\n")
    
    # Base 1 - Original (125k vicinais)
    print("📍 Base 1 - Original (5 filtros)")
    base1_path = resultados_dir / "vicinais_sp.gpkg"
    if base1_path.exists():
        gdf1 = gpd.read_file(base1_path)
        # Converter para WGS84 (EPSG:4326) para Leaflet
        gdf1 = gdf1.to_crs(epsg=4326)
        
        # Selecionar apenas colunas essenciais para reduzir tamanho
        cols_essenciais = ['geometry', 'tipo_osm', 'nome', 'extensao_m']
        cols_disponiveis = [col for col in cols_essenciais if col in gdf1.columns]
        if 'geometry' not in cols_disponiveis:
            cols_disponiveis.insert(0, 'geometry')
        
        gdf1_export = gdf1[cols_disponiveis]
        
        output_path = geojson_dir / "base1_original.geojson"
        gdf1_export.to_file(output_path, driver='GeoJSON')
        
        file_size_mb = output_path.stat().st_size / (1024 * 1024)
        print(f"   ✅ Exportado: {len(gdf1_export):,} vicinais | {file_size_mb:.2f} MB")
        print(f"   📁 {output_path}")
    else:
        print(f"   ⚠️ Arquivo não encontrado: {base1_path}")
    
    # Base 2 - Simples (379k vicinais)
    print("\n📍 Base 2 - Simples (1 filtro)")
    base2_path = resultados_dir / "vicinais_simples.gpkg"
    if base2_path.exists():
        gdf2 = gpd.read_file(base2_path)
        gdf2 = gdf2.to_crs(epsg=4326)
        
        cols_disponiveis = [col for col in cols_essenciais if col in gdf2.columns]
        if 'geometry' not in cols_disponiveis:
            cols_disponiveis.insert(0, 'geometry')
        
        gdf2_export = gdf2[cols_disponiveis]
        
        output_path = geojson_dir / "base2_simples.geojson"
        gdf2_export.to_file(output_path, driver='GeoJSON')
        
        file_size_mb = output_path.stat().st_size / (1024 * 1024)
        print(f"   ✅ Exportado: {len(gdf2_export):,} vicinais | {file_size_mb:.2f} MB")
        print(f"   📁 {output_path}")
    else:
        print(f"   ⚠️ Arquivo não encontrado: {base2_path}")
    
    # Base 3 - Filtrada (168k vicinais) ✅
    print("\n📍 Base 3 - Filtrada (3 filtros) ✅")
    base3_path = resultados_dir / "vicinais_filtrado_tipo.gpkg"
    if base3_path.exists():
        gdf3 = gpd.read_file(base3_path)
        gdf3 = gdf3.to_crs(epsg=4326)
        
        cols_disponiveis = [col for col in cols_essenciais if col in gdf3.columns]
        if 'geometry' not in cols_disponiveis:
            cols_disponiveis.insert(0, 'geometry')
        
        gdf3_export = gdf3[cols_disponiveis]
        
        output_path = geojson_dir / "base3_filtrada.geojson"
        gdf3_export.to_file(output_path, driver='GeoJSON')
        
        file_size_mb = output_path.stat().st_size / (1024 * 1024)
        print(f"   ✅ Exportado: {len(gdf3_export):,} vicinais | {file_size_mb:.2f} MB")
        print(f"   📁 {output_path}")
    else:
        print(f"   ⚠️ Arquivo não encontrado: {base3_path}")
    
    # Malha DER-SP
    print("\n📍 Malha DER-SP")
    der_path = resultados_dir / "rede_vicinaisOSM_DER.gpkg"
    if der_path.exists():
        try:
            # Tentar ler sem especificar layer
            gdf_der = gpd.read_file(der_path)
            # Filtrar apenas DER-SP se houver coluna fonte
            if 'fonte' in gdf_der.columns:
                gdf_der = gdf_der[gdf_der['fonte'] == 'DER']
            
            gdf_der = gdf_der.to_crs(epsg=4326)
            
            cols_disponiveis = [col for col in ['geometry', 'nome', 'tipo', 'extensao_m'] if col in gdf_der.columns]
            if 'geometry' not in cols_disponiveis:
                cols_disponiveis.insert(0, 'geometry')
            
            gdf_der_export = gdf_der[cols_disponiveis]
            
            output_path = geojson_dir / "malha_der.geojson"
            gdf_der_export.to_file(output_path, driver='GeoJSON')
            
            file_size_mb = output_path.stat().st_size / (1024 * 1024)
            print(f"   ✅ Exportado: {len(gdf_der_export):,} trechos | {file_size_mb:.2f} MB")
            print(f"   📁 {output_path}")
        except Exception as e:
            print(f"   ⚠️ Erro ao exportar DER: {e}")
    else:
        print(f"   ⚠️ Arquivo não encontrado: {der_path}")
    
    print("\n✨ Exportação concluída!")
    print(f"📂 GeoJSONs salvos em: {geojson_dir.absolute()}")
    
    # Criar arquivo de metadados
    metadata = {
        "base1_original": {
            "nome": "Base 1 - Original",
            "descricao": "5 filtros: highway + ref + DER buffer + urbano + 200m",
            "arquivo": "base1_original.geojson",
            "cor": "#2196F3"
        },
        "base2_simples": {
            "nome": "Base 2 - Simples",
            "descricao": "1 filtro: buffer DER 200m",
            "arquivo": "base2_simples.geojson",
            "cor": "#FF9800"
        },
        "base3_filtrada": {
            "nome": "Base 3 - Filtrada ✅",
            "descricao": "3 filtros: highway + ref IS NULL + 200m",
            "arquivo": "base3_filtrada.geojson",
            "cor": "#4CAF50"
        },
        "malha_der": {
            "nome": "Malha DER-SP",
            "descricao": "Rodovias estaduais",
            "arquivo": "malha_der.geojson",
            "cor": "#D32F2F"
        }
    }
    
    metadata_path = geojson_dir / "metadata.json"
    with open(metadata_path, 'w', encoding='utf-8') as f:
        json.dump(metadata, f, indent=2, ensure_ascii=False)
    
    print(f"📝 Metadados salvos: {metadata_path}")

if __name__ == "__main__":
    exportar_para_geojson()
