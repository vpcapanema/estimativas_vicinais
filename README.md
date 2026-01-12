# 🛣️ Identificação de Estradas Vicinais Municipais - São Paulo

## 🎯 Bem-vindo!

Este projeto desenvolve uma **metodologia objetiva e reproduzível** para identificar e mapear **estradas vicinais de responsabilidade municipal** no Estado de São Paulo usando dados do **OpenStreetMap (OSM)** + **IBGE**.

---

## 🚀 COMECE AQUI

### 📚 Navegação Rápida
👉 **Ver todos os documentos:** [`INDICE.md`](INDICE.md) 📚

### Primeira Vez?
👉 **Leia:** [`INICIO_RAPIDO.md`](INICIO_RAPIDO.md) ⭐⭐⭐ (5 comandos)

### Quer Visão Geral?
👉 **Leia:** [`RESUMO_EXECUTIVO.md`](RESUMO_EXECUTIVO.md) ⭐⭐ (5 min)

### Quer Ver o Fluxo?
👉 **Leia:** [`FLUXOGRAMA.md`](FLUXOGRAMA.md) ⭐⭐ (visual)

### Guia Completo?
👉 **Leia:** [`GUIA_EXECUCAO.md`](GUIA_EXECUCAO.md) ⭐ (detalhado)

---

## 📋 Descrição do Projeto

Este projeto tem como objetivo desenvolver uma metodologia objetiva e reproduzível para identificação e mapeamento de estradas vicinais de responsabilidade municipal no Estado de São Paulo, utilizando dados geoespaciais colaborativos do OpenStreetMap (OSM).

## 🎯 Objetivos

- Desenvolver metodologia de inferência de estradas vicinais a partir de dados OSM
- Implementar pipeline automatizado de processamento
- Gerar camada geoespacial completa da malha vicinal municipal de São Paulo
- Validar resultados com fontes oficiais
- Produzir artigo científico com resultados e análises

## 📁 Estrutura do Projeto

```
ESTUDO_VICINAIS/
├── dados/
│   ├── osm/              # Dados OpenStreetMap
│   ├── ibge/             # Limites municipais e setores censitários
│   └── areas_urbanas/    # Polígonos de áreas urbanas
├── scripts/
│   ├── 01_download_dados.py
│   ├── 02_importar_postgresql.py
│   ├── 03_processar_vicinais.py
│   ├── 04_validacao.py
│   ├── 05_estatisticas.py
│   └── 06_visualizacao.py
├── resultados/
│   ├── mapas/            # Mapas temáticos gerados
│   └── estatisticas/     # Tabelas e gráficos
├── artigo/
│   ├── artigo_estradas_vicinais.md
│   ├── figuras/          # Figuras do artigo
│   └── tabelas/          # Tabelas do artigo
└── DOCs/
    └── proposta_metodologica_estradas_vicinais_osm_1.docx
```

## 🛠️ Requisitos Técnicos

### Software
- Python 3.12+
- PostgreSQL 14+ com PostGIS 3+
- QGIS 3.34+ (opcional)

### Bibliotecas Python
```bash
pip install geopandas psycopg2-binary shapely matplotlib contextily pandas numpy
```

## 📊 Metodologia

### 1. Aquisição de Dados
- **OSM**: Download via Geofabrik
- **IBGE**: Malha municipal e setores censitários
- **Áreas urbanas**: Derivadas dos setores censitários

### 2. Critérios de Classificação

#### Inclusão:
- `highway` IN ('tertiary', 'unclassified', 'residential', 'service', 'track')
- Localização em área rural
- Comprimento > 200 metros
- Dentro de limites municipais

#### Exclusão:
- `highway` IN ('motorway', 'trunk', 'primary', 'secondary')
- Tag `ref` com BR- ou SP-
- `service` IN ('parking_aisle', 'driveway', 'alley')
- Localização em área urbana

### 3. Pipeline de Processamento

```mermaid
graph TD
    A[Download OSM] --> B[Importar PostgreSQL]
    C[Download IBGE] --> B
    B --> D[Aplicar Filtros]
    D --> E[Classificação Rural/Urbano]
    E --> F[Associação Municipal]
    F --> G[Cálculo de Métricas]
    G --> H[Validação]
    H --> I[Visualização]
    I --> J[Artigo Científico]
```

## 📝 Etapas do Trabalho

- [x] Estruturação do projeto
- [x] Criação do template do artigo científico
- [ ] Download e preparação dos dados
- [ ] Implementação do pipeline de processamento
- [ ] Validação dos resultados
- [ ] Análise estatística
- [ ] Geração de mapas e gráficos
- [ ] Redação do artigo completo
- [ ] Revisão e formatação
- [ ] Compilação do PDF final

## 📖 Referências Base

- Haklay, M., & Weber, P. (2008). OpenStreetMap: User-Generated Street Maps.
- Barrington-Leigh, C., & Millard-Ball, A. (2017). The world's user-generated road map is more than 80% complete.
- IBGE. Malha Municipal Digital.
- OpenStreetMap Wiki: https://wiki.openstreetmap.org/

## 👥 Autores

[A definir]

## 📄 Licença

[A definir]

## 📧 Contato

[A definir]

---

**Última atualização:** 25 de novembro de 2025
