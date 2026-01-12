"""
Script para gerar mapa da área de estudo (Estado de São Paulo)
para inclusão no artigo
"""
import geopandas as gpd
import matplotlib.pyplot as plt
import contextily as ctx
from matplotlib.patches import Patch
import os

# Configurar diretório de saída
output_dir = r'D:\ESTUDO_VICINAIS\artigo\figuras'
os.makedirs(output_dir, exist_ok=True)

# Carregar limites municipais de SP
print("Carregando dados...")
municipios_path = r'D:\ESTUDO_VICINAIS\dados\SP_Municipios_2024 (1)\SP_Municipios_2024.shp'

try:
    municipios = gpd.read_file(municipios_path)
except:
    # Tentar caminho alternativo
    municipios_path = r'D:\ESTUDO_VICINAIS\dados\ibge\SP_Municipios_2024.shp'
    municipios = gpd.read_file(municipios_path)

print(f"Municípios carregados: {len(municipios)}")

# Reprojetar para Web Mercator (para contextily)
municipios_wm = municipios.to_crs(epsg=3857)

# Criar limite do estado (dissolve)
estado_wm = municipios_wm.dissolve()

# Criar figura
fig, ax = plt.subplots(1, 1, figsize=(12, 10))

# Plotar municípios
municipios_wm.plot(
    ax=ax,
    facecolor='#e8f4e8',
    edgecolor='#999999',
    linewidth=0.3,
    alpha=0.8
)

# Plotar contorno do estado
estado_wm.boundary.plot(
    ax=ax,
    edgecolor='#2d5a2d',
    linewidth=2
)

# Adicionar mapa base
try:
    ctx.add_basemap(
        ax,
        source=ctx.providers.CartoDB.Positron,
        zoom=7
    )
except Exception as e:
    print(f"Não foi possível adicionar basemap: {e}")

# Configurar título e rótulos
ax.set_title('Estado de São Paulo - Área de Estudo', fontsize=16, fontweight='bold', pad=20)
ax.set_xlabel('Longitude', fontsize=12)
ax.set_ylabel('Latitude', fontsize=12)

# Adicionar informações
info_text = f"645 municípios\n248.219 km²"
ax.text(
    0.02, 0.98, info_text,
    transform=ax.transAxes,
    fontsize=11,
    verticalalignment='top',
    bbox=dict(boxstyle='round', facecolor='white', alpha=0.9)
)

# Adicionar escala aproximada (texto simples)
ax.text(
    0.98, 0.02, '0  50  100 km',
    transform=ax.transAxes,
    fontsize=10,
    horizontalalignment='right',
    verticalalignment='bottom',
    bbox=dict(boxstyle='round', facecolor='white', alpha=0.9)
)

# Adicionar norte
ax.annotate('N', xy=(0.95, 0.95), xycoords='axes fraction',
            fontsize=16, fontweight='bold', ha='center',
            arrowprops=dict(arrowstyle='->', lw=2))

# Remover eixos (opcional - manter para referência)
# ax.set_axis_off()

# Ajustar layout
plt.tight_layout()

# Salvar figura
output_path = os.path.join(output_dir, 'fig01_area_estudo.png')
plt.savefig(output_path, dpi=300, bbox_inches='tight', facecolor='white')
print(f"Figura salva em: {output_path}")

# Salvar também em PDF para qualidade vetorial
output_pdf = os.path.join(output_dir, 'fig01_area_estudo.pdf')
plt.savefig(output_pdf, bbox_inches='tight', facecolor='white')
print(f"PDF salvo em: {output_pdf}")

plt.close()
print("Concluído!")
