"""
Script para gerar figuras estilizadas para o relatório de estradas municipais
Mantém o mesmo estilo visual do mapa de área de estudo
"""
import geopandas as gpd
import matplotlib.pyplot as plt
import contextily as ctx
from matplotlib.patches import Patch
from matplotlib.lines import Line2D
import os
import warnings
warnings.filterwarnings('ignore')

# Configurar diretório de saída
output_dir = r'D:\ESTUDO_VICINAIS\artigo\figuras'
os.makedirs(output_dir, exist_ok=True)

# Carregar dados
print("Carregando dados...")

# Limites municipais
municipios_path = r'D:\ESTUDO_VICINAIS\dados\SP_Municipios_2024 (1)\SP_Municipios_2024.shp'
try:
    municipios = gpd.read_file(municipios_path)
except:
    municipios_path = r'D:\ESTUDO_VICINAIS\dados\ibge\SP_Municipios_2024.shp'
    municipios = gpd.read_file(municipios_path)

# Reprojetar para Web Mercator
municipios_wm = municipios.to_crs(epsg=3857)
estado_wm = municipios_wm.dissolve()

# Estradas municipais
vicinais = gpd.read_file(r'D:\ESTUDO_VICINAIS\resultados\vicinais_sp.gpkg')
vicinais_wm = vicinais.to_crs(epsg=3857)

# Hierarquia de rotas
hierarquia = gpd.read_file(r'D:\ESTUDO_VICINAIS\resultados\hierarquia_rotas.gpkg')
hierarquia_wm = hierarquia.to_crs(epsg=3857)

print(f"Municípios: {len(municipios)}")
print(f"Segmentos vicinais: {len(vicinais)}")
print(f"Rotas hierarquizadas: {len(hierarquia)}")

# ============================================================
# FIGURA 1: REDE COMPLETA DE RODOVIAS MUNICIPAIS
# ============================================================
print("\nGerando Figura 1: Rede Completa...")

fig, ax = plt.subplots(1, 1, figsize=(14, 11))

# Plotar contorno do estado (fundo)
estado_wm.plot(ax=ax, facecolor='#f5f5f5', edgecolor='#666666', linewidth=1.5)

# Plotar todas as estradas municipais
vicinais_wm.plot(ax=ax, color='#d62728', linewidth=0.15, alpha=0.7)

# Plotar contorno do estado (borda)
estado_wm.boundary.plot(ax=ax, edgecolor='#333333', linewidth=2)

# Adicionar mapa base
try:
    ctx.add_basemap(ax, source=ctx.providers.CartoDB.Positron, zoom=7, alpha=0.3)
except:
    pass

# Título
ax.set_title('Rede de Rodovias Municipais do Estado de São Paulo', 
             fontsize=16, fontweight='bold', pad=20)

# Legenda
legend_elements = [
    Line2D([0], [0], color='#d62728', linewidth=2, label='Rodovias Municipais'),
    Patch(facecolor='#f5f5f5', edgecolor='#333333', label='Limite do Estado')
]
ax.legend(handles=legend_elements, loc='lower left', fontsize=11, 
          framealpha=0.95, edgecolor='#cccccc')

# Info box
info_text = f"125.944 segmentos\n166.428 km de extensão"
ax.text(0.02, 0.98, info_text, transform=ax.transAxes, fontsize=11,
        verticalalignment='top', bbox=dict(boxstyle='round', facecolor='white', alpha=0.95))

# Escala
ax.text(0.98, 0.02, '0   50   100 km', transform=ax.transAxes, fontsize=10,
        ha='right', va='bottom', bbox=dict(boxstyle='round', facecolor='white', alpha=0.9))

# Norte
ax.annotate('N', xy=(0.96, 0.96), xycoords='axes fraction',
            fontsize=14, fontweight='bold', ha='center')
ax.annotate('', xy=(0.96, 0.92), xycoords='axes fraction',
            xytext=(0.96, 0.88), textcoords='axes fraction',
            arrowprops=dict(arrowstyle='->', lw=1.5, color='black'))

ax.set_axis_off()
plt.tight_layout()
plt.savefig(os.path.join(output_dir, 'fig_rede_completa.png'), dpi=300, bbox_inches='tight', facecolor='white')
plt.close()
print("  Salvo: fig_rede_completa.png")


# ============================================================
# FIGURA 2: CLASSIFICAÇÃO POR TIPO DE VIA (highway)
# ============================================================
print("\nGerando Figura 2: Classificação por Tipo de Via...")

fig, ax = plt.subplots(1, 1, figsize=(14, 11))

# Plotar contorno do estado (fundo)
estado_wm.plot(ax=ax, facecolor='#f5f5f5', edgecolor='#666666', linewidth=1.5)

# Cores para cada tipo de highway
cores_highway = {
    'tertiary': '#1f77b4',      # Azul
    'unclassified': '#ff7f0e',  # Laranja
    'track': '#2ca02c'          # Verde
}

# Plotar cada tipo separadamente (do menos para o mais importante)
for highway_type in ['track', 'unclassified', 'tertiary']:
    subset = vicinais_wm[vicinais_wm['highway'] == highway_type]
    if len(subset) > 0:
        lw = 0.3 if highway_type == 'tertiary' else 0.15
        subset.plot(ax=ax, color=cores_highway[highway_type], linewidth=lw, alpha=0.7)

# Plotar contorno do estado
estado_wm.boundary.plot(ax=ax, edgecolor='#333333', linewidth=2)

# Basemap
try:
    ctx.add_basemap(ax, source=ctx.providers.CartoDB.Positron, zoom=7, alpha=0.3)
except:
    pass

# Título
ax.set_title('Classificação das Rodovias Municipais por Tipo de Via', 
             fontsize=16, fontweight='bold', pad=20)

# Legenda
legend_elements = [
    Line2D([0], [0], color='#1f77b4', linewidth=2.5, label='Tertiary (5,6%)'),
    Line2D([0], [0], color='#ff7f0e', linewidth=2, label='Unclassified (60,2%)'),
    Line2D([0], [0], color='#2ca02c', linewidth=1.5, label='Track (34,2%)')
]
ax.legend(handles=legend_elements, loc='lower left', fontsize=11,
          framealpha=0.95, edgecolor='#cccccc', title='Tipo de Via (highway)')

# Info box
info_text = "Tertiary: 7.072 seg.\nUnclassified: 75.782 seg.\nTrack: 43.090 seg."
ax.text(0.02, 0.98, info_text, transform=ax.transAxes, fontsize=10,
        verticalalignment='top', bbox=dict(boxstyle='round', facecolor='white', alpha=0.95))

# Escala e Norte
ax.text(0.98, 0.02, '0   50   100 km', transform=ax.transAxes, fontsize=10,
        ha='right', va='bottom', bbox=dict(boxstyle='round', facecolor='white', alpha=0.9))
ax.annotate('N', xy=(0.96, 0.96), xycoords='axes fraction', fontsize=14, fontweight='bold', ha='center')
ax.annotate('', xy=(0.96, 0.92), xycoords='axes fraction',
            xytext=(0.96, 0.88), textcoords='axes fraction',
            arrowprops=dict(arrowstyle='->', lw=1.5, color='black'))

ax.set_axis_off()
plt.tight_layout()
plt.savefig(os.path.join(output_dir, 'fig_classificacao_highway.png'), dpi=300, bbox_inches='tight', facecolor='white')
plt.close()
print("  Salvo: fig_classificacao_highway.png")


# ============================================================
# FIGURA 3: HIERARQUIZAÇÃO DAS ROTAS (Classes A-E)
# ============================================================
print("\nGerando Figura 3: Hierarquização das Rotas...")

fig, ax = plt.subplots(1, 1, figsize=(14, 11))

# Plotar contorno do estado (fundo)
estado_wm.plot(ax=ax, facecolor='#f5f5f5', edgecolor='#666666', linewidth=1.5)

# Cores para hierarquia (do mais baixo para o mais alto para sobreposição correta)
cores_hierarquia = {
    'E (muito baixa)': '#d9d9d9',   # Cinza claro
    'D (baixa)': '#a6cee3',         # Azul claro
    'C (média)': '#33a02c',         # Verde
    'B (alta)': '#ff7f00',          # Laranja
    'A (muito alta)': '#e31a1c'     # Vermelho
}

ordem_classes = ['E (muito baixa)', 'D (baixa)', 'C (média)', 'B (alta)', 'A (muito alta)']
linewidths = {'E (muito baixa)': 0.2, 'D (baixa)': 0.3, 'C (média)': 0.4, 'B (alta)': 0.5, 'A (muito alta)': 0.7}

for classe in ordem_classes:
    subset = hierarquia_wm[hierarquia_wm['classe'] == classe]
    if len(subset) > 0:
        subset.plot(ax=ax, color=cores_hierarquia[classe], linewidth=linewidths[classe], alpha=0.8)

# Plotar contorno do estado
estado_wm.boundary.plot(ax=ax, edgecolor='#333333', linewidth=2)

# Basemap
try:
    ctx.add_basemap(ax, source=ctx.providers.CartoDB.Positron, zoom=7, alpha=0.3)
except:
    pass

# Título
ax.set_title('Hierarquização das Rotas por Frequência de Uso', 
             fontsize=16, fontweight='bold', pad=20)

# Legenda (ordem invertida para exibir do maior para o menor)
legend_elements = [
    Line2D([0], [0], color='#e31a1c', linewidth=3, label='A - Muito Alta (7.502)'),
    Line2D([0], [0], color='#ff7f00', linewidth=2.5, label='B - Alta (7.504)'),
    Line2D([0], [0], color='#33a02c', linewidth=2, label='C - Média (7.502)'),
    Line2D([0], [0], color='#a6cee3', linewidth=1.5, label='D - Baixa (7.504)'),
    Line2D([0], [0], color='#d9d9d9', linewidth=1, label='E - Muito Baixa (7.552)')
]
ax.legend(handles=legend_elements, loc='lower left', fontsize=10,
          framealpha=0.95, edgecolor='#cccccc', title='Classe de Importância')

# Info box
info_text = "37.564 rotas calculadas\n2.146.317 km percorridos\nDistância média: 57,14 km"
ax.text(0.02, 0.98, info_text, transform=ax.transAxes, fontsize=10,
        verticalalignment='top', bbox=dict(boxstyle='round', facecolor='white', alpha=0.95))

# Escala e Norte
ax.text(0.98, 0.02, '0   50   100 km', transform=ax.transAxes, fontsize=10,
        ha='right', va='bottom', bbox=dict(boxstyle='round', facecolor='white', alpha=0.9))
ax.annotate('N', xy=(0.96, 0.96), xycoords='axes fraction', fontsize=14, fontweight='bold', ha='center')
ax.annotate('', xy=(0.96, 0.92), xycoords='axes fraction',
            xytext=(0.96, 0.88), textcoords='axes fraction',
            arrowprops=dict(arrowstyle='->', lw=1.5, color='black'))

ax.set_axis_off()
plt.tight_layout()
plt.savefig(os.path.join(output_dir, 'fig_hierarquizacao_rotas.png'), dpi=300, bbox_inches='tight', facecolor='white')
plt.close()
print("  Salvo: fig_hierarquizacao_rotas.png")


# ============================================================
# FIGURA 4: CLASSIFICAÇÃO POR PAVIMENTAÇÃO
# ============================================================
print("\nGerando Figura 4: Classificação por Pavimentação...")

fig, ax = plt.subplots(1, 1, figsize=(14, 11))

# Plotar contorno do estado (fundo)
estado_wm.plot(ax=ax, facecolor='#f5f5f5', edgecolor='#666666', linewidth=1.5)

# Classificar pavimentação
def classificar_pavimento(surface):
    if pd.isna(surface) or surface == '' or surface is None:
        return 'Não informado'
    surface_lower = str(surface).lower()
    if surface_lower in ['asphalt', 'paved', 'concrete']:
        return 'Pavimentado'
    else:
        return 'Não pavimentado'

import pandas as pd
vicinais_wm = vicinais_wm.copy()
vicinais_wm['pav_class'] = vicinais_wm['surface'].apply(classificar_pavimento)

# Cores para pavimentação
cores_pav = {
    'Não informado': '#bdbdbd',
    'Não pavimentado': '#d95f02',
    'Pavimentado': '#1b9e77'
}

for pav_type in ['Não informado', 'Não pavimentado', 'Pavimentado']:
    subset = vicinais_wm[vicinais_wm['pav_class'] == pav_type]
    if len(subset) > 0:
        lw = 0.4 if pav_type == 'Pavimentado' else 0.15
        subset.plot(ax=ax, color=cores_pav[pav_type], linewidth=lw, alpha=0.7)

# Plotar contorno do estado
estado_wm.boundary.plot(ax=ax, edgecolor='#333333', linewidth=2)

# Basemap
try:
    ctx.add_basemap(ax, source=ctx.providers.CartoDB.Positron, zoom=7, alpha=0.3)
except:
    pass

# Título
ax.set_title('Classificação das Rodovias Municipais por Tipo de Pavimento', 
             fontsize=16, fontweight='bold', pad=20)

# Contar
n_nao_info = len(vicinais_wm[vicinais_wm['pav_class'] == 'Não informado'])
n_nao_pav = len(vicinais_wm[vicinais_wm['pav_class'] == 'Não pavimentado'])
n_pav = len(vicinais_wm[vicinais_wm['pav_class'] == 'Pavimentado'])
total = n_nao_info + n_nao_pav + n_pav

# Legenda
legend_elements = [
    Line2D([0], [0], color='#1b9e77', linewidth=2.5, label=f'Pavimentado ({n_pav:,} - {100*n_pav/total:.1f}%)'),
    Line2D([0], [0], color='#d95f02', linewidth=2, label=f'Não pavimentado ({n_nao_pav:,} - {100*n_nao_pav/total:.1f}%)'),
    Line2D([0], [0], color='#bdbdbd', linewidth=1.5, label=f'Não informado ({n_nao_info:,} - {100*n_nao_info/total:.1f}%)')
]
ax.legend(handles=legend_elements, loc='lower left', fontsize=10,
          framealpha=0.95, edgecolor='#cccccc', title='Tipo de Pavimento')

# Info box
info_text = "97% não pavimentadas\n(considerando informados)"
ax.text(0.02, 0.98, info_text, transform=ax.transAxes, fontsize=11,
        verticalalignment='top', bbox=dict(boxstyle='round', facecolor='white', alpha=0.95))

# Escala e Norte
ax.text(0.98, 0.02, '0   50   100 km', transform=ax.transAxes, fontsize=10,
        ha='right', va='bottom', bbox=dict(boxstyle='round', facecolor='white', alpha=0.9))
ax.annotate('N', xy=(0.96, 0.96), xycoords='axes fraction', fontsize=14, fontweight='bold', ha='center')
ax.annotate('', xy=(0.96, 0.92), xycoords='axes fraction',
            xytext=(0.96, 0.88), textcoords='axes fraction',
            arrowprops=dict(arrowstyle='->', lw=1.5, color='black'))

ax.set_axis_off()
plt.tight_layout()
plt.savefig(os.path.join(output_dir, 'fig_pavimentacao.png'), dpi=300, bbox_inches='tight', facecolor='white')
plt.close()
print("  Salvo: fig_pavimentacao.png")


print("\n" + "="*50)
print("Todas as figuras foram geradas com sucesso!")
print("="*50)
