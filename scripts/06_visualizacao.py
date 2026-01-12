#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script 06: Visualização e Geração de Mapas
Projeto: Identificação de Estradas Vicinais Municipais - São Paulo

Este script gera visualizações cartográficas e gráficos para o artigo:
- Mapa da distribuição das estradas vicinais
- Mapas temáticos por município
- Gráficos estatísticos

Autor: [Nome]
Data: 25/11/2025
"""

import sys
from pathlib import Path
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import geopandas as gpd
import pandas as pd
from sqlalchemy import create_engine
import contextily as ctx
import seaborn as sns

# Configurar estilo
plt.style.use('seaborn-v0_8-darkgrid')
sns.set_palette("husl")

# Importar configurações
sys.path.append(str(Path(__file__).parent))
from config import (
    DB_CONNECTION_STRING, TABELAS, FIGURAS_DIR,
    DPI_FIGURAS, TAMANHO_FIGURA, CORES_MAPA, EPSG_TARGET
)


def carregar_dados():
    """Carrega dados do PostgreSQL"""
    print("Carregando dados...")
    
    engine = create_engine(DB_CONNECTION_STRING)
    
    # Carregar vicinais
    vicinais = gpd.read_postgis(
        f"SELECT * FROM {TABELAS['vicinais']} LIMIT 10000",  # Limitar para teste
        engine,
        geom_col='geom'
    )
    
    # Carregar municípios
    municipios = gpd.read_postgis(
        f"SELECT * FROM {TABELAS['municipios']}",
        engine,
        geom_col='geom'
    )
    
    # Carregar estatísticas
    stats = pd.read_sql_query(
        f"SELECT * FROM {TABELAS['estatisticas_mun']}",
        engine
    )
    
    print(f"✓ Vicinais carregadas: {len(vicinais):,}")
    print(f"✓ Municípios carregados: {len(municipios):,}")
    print(f"✓ Estatísticas carregadas: {len(stats):,}")
    
    return vicinais, municipios, stats


def mapa_estado_completo(vicinais, municipios):
    """Gera mapa do estado completo com estradas vicinais"""
    
    print("\nGerando mapa do estado...")
    
    fig, ax = plt.subplots(figsize=(16, 12))
    
    # Plotar municípios
    municipios.plot(
        ax=ax,
        color='white',
        edgecolor='gray',
        linewidth=0.3,
        alpha=0.5
    )
    
    # Plotar vicinais
    vicinais.plot(
        ax=ax,
        color=CORES_MAPA['vicinal'],
        linewidth=0.5,
        alpha=0.7
    )
    
    # Configurações
    ax.set_title(
        'Estradas Vicinais Municipais - Estado de São Paulo',
        fontsize=20,
        fontweight='bold',
        pad=20
    )
    ax.set_xlabel('Longitude', fontsize=12)
    ax.set_ylabel('Latitude', fontsize=12)
    ax.grid(True, alpha=0.3)
    
    # Legenda
    legend_elements = [
        mpatches.Patch(facecolor=CORES_MAPA['vicinal'], label='Estradas Vicinais'),
        mpatches.Patch(facecolor='white', edgecolor='gray', label='Limites Municipais')
    ]
    ax.legend(handles=legend_elements, loc='lower left', fontsize=12)
    
    # Salvar
    output_path = FIGURAS_DIR / 'mapa_estado_vicinais.png'
    plt.tight_layout()
    plt.savefig(output_path, dpi=DPI_FIGURAS, bbox_inches='tight')
    print(f"✓ Mapa salvo: {output_path}")
    
    plt.close()


def mapa_densidade_municipal(municipios, stats):
    """Gera mapa coroplético de densidade de vicinais por município"""
    
    print("Gerando mapa de densidade...")
    
    # Juntar dados
    municipios_stats = municipios.merge(
        stats[['cod_municipio', 'densidade_km_por_km2']],
        left_on='cd_mun',
        right_on='cod_municipio',
        how='left'
    )
    
    fig, ax = plt.subplots(figsize=(16, 12))
    
    # Plotar coroplético
    municipios_stats.plot(
        column='densidade_km_por_km2',
        ax=ax,
        cmap='YlOrRd',
        legend=True,
        legend_kwds={
            'label': 'Densidade (km/km²)',
            'orientation': 'horizontal',
            'shrink': 0.8,
            'pad': 0.05
        },
        edgecolor='gray',
        linewidth=0.3,
        missing_kwds={'color': 'lightgray', 'label': 'Sem dados'}
    )
    
    ax.set_title(
        'Densidade de Estradas Vicinais por Município',
        fontsize=20,
        fontweight='bold',
        pad=20
    )
    ax.set_xlabel('Longitude', fontsize=12)
    ax.set_ylabel('Latitude', fontsize=12)
    ax.grid(True, alpha=0.3)
    
    # Salvar
    output_path = FIGURAS_DIR / 'mapa_densidade_municipal.png'
    plt.tight_layout()
    plt.savefig(output_path, dpi=DPI_FIGURAS, bbox_inches='tight')
    print(f"✓ Mapa salvo: {output_path}")
    
    plt.close()


def grafico_top20_municipios(stats):
    """Gera gráfico de barras dos top 20 municípios"""
    
    print("Gerando gráfico top 20 municípios...")
    
    top20 = stats.nlargest(20, 'extensao_total_km')
    
    fig, ax = plt.subplots(figsize=(14, 10))
    
    bars = ax.barh(
        top20['nome_municipio'],
        top20['extensao_total_km'],
        color=CORES_MAPA['vicinal']
    )
    
    ax.set_xlabel('Extensão Total (km)', fontsize=14, fontweight='bold')
    ax.set_ylabel('Município', fontsize=14, fontweight='bold')
    ax.set_title(
        'Top 20 Municípios - Extensão de Estradas Vicinais',
        fontsize=16,
        fontweight='bold',
        pad=20
    )
    ax.grid(axis='x', alpha=0.3)
    
    # Adicionar valores nas barras
    for i, bar in enumerate(bars):
        width = bar.get_width()
        ax.text(
            width,
            bar.get_y() + bar.get_height()/2,
            f' {width:.1f} km',
            va='center',
            fontsize=10
        )
    
    # Inverter eixo Y para o maior ficar no topo
    ax.invert_yaxis()
    
    # Salvar
    output_path = FIGURAS_DIR / 'grafico_top20_municipios.png'
    plt.tight_layout()
    plt.savefig(output_path, dpi=DPI_FIGURAS, bbox_inches='tight')
    print(f"✓ Gráfico salvo: {output_path}")
    
    plt.close()


def grafico_distribuicao_highway(vicinais):
    """Gera gráfico de distribuição por tipo de via"""
    
    print("Gerando gráfico de distribuição por highway...")
    
    # Contar por tipo
    contagem = vicinais['highway'].value_counts()
    
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 6))
    
    # Gráfico de barras
    contagem.plot(
        kind='bar',
        ax=ax1,
        color=CORES_MAPA['vicinal']
    )
    ax1.set_title('Número de Segmentos por Tipo de Via', fontsize=14, fontweight='bold')
    ax1.set_xlabel('Tipo de Via (highway)', fontsize=12)
    ax1.set_ylabel('Número de Segmentos', fontsize=12)
    ax1.grid(axis='y', alpha=0.3)
    ax1.tick_params(axis='x', rotation=45)
    
    # Gráfico de pizza
    contagem.plot(
        kind='pie',
        ax=ax2,
        autopct='%1.1f%%',
        startangle=90,
        colors=sns.color_palette("husl", len(contagem))
    )
    ax2.set_title('Proporção por Tipo de Via', fontsize=14, fontweight='bold')
    ax2.set_ylabel('')
    
    # Salvar
    output_path = FIGURAS_DIR / 'grafico_distribuicao_highway.png'
    plt.tight_layout()
    plt.savefig(output_path, dpi=DPI_FIGURAS, bbox_inches='tight')
    print(f"✓ Gráfico salvo: {output_path}")
    
    plt.close()


def grafico_histograma_extensao(stats):
    """Gera histograma de distribuição de extensão por município"""
    
    print("Gerando histograma de extensão...")
    
    fig, ax = plt.subplots(figsize=(12, 6))
    
    ax.hist(
        stats['extensao_total_km'],
        bins=50,
        color=CORES_MAPA['vicinal'],
        edgecolor='black',
        alpha=0.7
    )
    
    ax.set_title(
        'Distribuição de Extensão de Vicinais por Município',
        fontsize=16,
        fontweight='bold',
        pad=20
    )
    ax.set_xlabel('Extensão Total (km)', fontsize=12)
    ax.set_ylabel('Frequência (número de municípios)', fontsize=12)
    ax.grid(axis='y', alpha=0.3)
    
    # Adicionar estatísticas
    media = stats['extensao_total_km'].mean()
    mediana = stats['extensao_total_km'].median()
    
    ax.axvline(media, color='red', linestyle='--', linewidth=2, label=f'Média: {media:.1f} km')
    ax.axvline(mediana, color='blue', linestyle='--', linewidth=2, label=f'Mediana: {mediana:.1f} km')
    ax.legend(fontsize=12)
    
    # Salvar
    output_path = FIGURAS_DIR / 'histograma_extensao_municipal.png'
    plt.tight_layout()
    plt.savefig(output_path, dpi=DPI_FIGURAS, bbox_inches='tight')
    print(f"✓ Histograma salvo: {output_path}")
    
    plt.close()


def main():
    """Função principal"""
    
    print("="*70)
    print("VISUALIZAÇÃO E GERAÇÃO DE MAPAS")
    print("="*70)
    print()
    
    try:
        # Carregar dados
        vicinais, municipios, stats = carregar_dados()
        
        # Gerar visualizações
        mapa_estado_completo(vicinais, municipios)
        mapa_densidade_municipal(municipios, stats)
        grafico_top20_municipios(stats)
        grafico_distribuicao_highway(vicinais)
        grafico_histograma_extensao(stats)
        
        print("\n" + "="*70)
        print("✓ VISUALIZAÇÕES GERADAS COM SUCESSO!")
        print("="*70)
        print(f"\nFiguras salvas em: {FIGURAS_DIR}")
        
    except Exception as e:
        print(f"\n✗ Erro: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
