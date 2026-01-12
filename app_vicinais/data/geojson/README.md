# 🛣️ Mapas Interativos - Instruções

## Arquivos GeoJSON Não Incluídos

Os arquivos GeoJSON completos não estão incluídos no repositório devido ao tamanho (124-284 MB cada).

### 📥 Para Gerar os GeoJSON Localmente

Execute o script de exportação:

```bash
# Ativar ambiente virtual
.venv\Scripts\Activate.ps1  # Windows
source .venv/bin/activate  # Linux/Mac

# Executar exportação
python scripts/exportar_geojson.py
```

Isso irá gerar:
- `app_vicinais/data/geojson/base1_original.geojson` (124 MB)
- `app_vicinais/data/geojson/base2_simples.geojson` (284 MB) 
- `app_vicinais/data/geojson/base3_filtrada.geojson` (170 MB)
- `app_vicinais/data/geojson/malha_der.geojson` (< 1 MB)
- `app_vicinais/data/geojson/metadata.json`

### 🌐 Abrir os Mapas

Depois de gerar os GeoJSON:

```bash
# Opção 1: Abrir diretamente
start app_vicinais/mapas_leaflet.html

# Opção 2: Servidor local Python
cd app_vicinais
python -m http.server 8000
# Acessar: http://localhost:8000/mapas_leaflet.html
```

### 📊 Tamanhos dos Arquivos

| Arquivo | Vicinais | Tamanho |
|---------|----------|---------|
| base1_original.geojson | 125.944 | ~124 MB |
| base2_simples.geojson | 379.742 | ~284 MB |
| base3_filtrada.geojson | 168.667 | ~170 MB |

### 💡 Alternativa: Hospedagem Externa

Para deploy em produção, considere:

1. **GitHub Releases**: Upload dos GeoJSON como assets
2. **CDN**: Cloudflare, AWS S3, Google Cloud Storage
3. **GitHub LFS**: Git Large File Storage
4. **Serviço de Tiles**: Mapbox, Carto, GeoServer

### ✅ Mapas HTML Leaflet Incluídos

Os arquivos HTML dos mapas (~10KB cada) **estão incluídos** no repositório:
- `mapa_leaflet_comparativo.html`
- `mapa_leaflet_base3.html`

Apenas os GeoJSON precisam ser gerados localmente ou hospedados externamente.
