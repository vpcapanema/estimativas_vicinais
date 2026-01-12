# 🔄 FLUXO DE TRABALHO - ETAPA 1
## Identificação de Estradas Vicinais Municipais

```
┌─────────────────────────────────────────────────────────────────┐
│                    ETAPA 1: IDENTIFICAÇÃO                        │
│              Estradas Vicinais Municipais - SP                   │
└─────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────┐
│  FASE 1: PREPARAÇÃO DO AMBIENTE                                  │
│  Tempo: 15-30 minutos                                            │
└─────────────────────────────────────────────────────────────────┘
    │
    ├─► 1.1 Instalar PostgreSQL 14+ + PostGIS 3+
    │        └─► CREATE DATABASE estradas_vicinais;
    │        └─► CREATE EXTENSION postgis;
    │
    ├─► 1.2 Instalar osm2pgsql
    │        └─► Windows: GitHub releases
    │        └─► Linux: apt install osm2pgsql
    │
    ├─► 1.3 Configurar Python
    │        └─► .\.venv\Scripts\Activate.ps1
    │        └─► python instalar_dependencias.py
    │
    └─► 1.4 Configurar .env
             └─► cp .env.example .env
             └─► Editar credenciais do PostgreSQL

┌─────────────────────────────────────────────────────────────────┐
│  FASE 2: AQUISIÇÃO DE DADOS                                      │
│  Tempo: 30-60 minutos                                            │
└─────────────────────────────────────────────────────────────────┘
    │
    └─► python scripts/01_download_dados.py
         │
         ├─► Download OSM Brasil
         │   └─► Geofabrik: brazil-latest.osm.pbf (~2GB)
         │   └─► dados/osm/brazil-latest.osm.pbf ✓
         │
         ├─► Download Municípios SP
         │   └─► IBGE: Malha Municipal 2022
         │   └─► dados/ibge/SP_Municipios_2022/ ✓
         │
         └─► Download Setores Censitários
             └─► IBGE: Censo 2010 (base 2019)
             └─► dados/ibge/sp_setores_censitarios/ ✓

┌─────────────────────────────────────────────────────────────────┐
│  FASE 3: IMPORTAÇÃO PARA POSTGRESQL                              │
│  Tempo: 1-3 horas                                                │
└─────────────────────────────────────────────────────────────────┘
    │
    ├─► 3.1 Importar OSM (osm2pgsql)
    │   └─► osm2pgsql -c -d estradas_vicinais ...
    │   └─► TABELA: planet_osm_roads ✓ (milhões de registros)
    │
    └─► 3.2 Importar IBGE (Python)
        └─► python scripts/02_importar_postgresql.py
        │
        ├─► Municípios SP
        │   └─► Reprojetar para EPSG:31983 (SIRGAS 2000/UTM23S)
        │   └─► TABELA: municipios_sp ✓ (645 municípios)
        │
        ├─► Áreas Urbanas
        │   └─► Filtrar setores censitários urbanos
        │   └─► Dissolver por município
        │   └─► TABELA: areas_urbanas_sp ✓
        │
        └─► Índices Espaciais
            └─► CREATE INDEX ... USING GIST(geom) ✓

┌─────────────────────────────────────────────────────────────────┐
│  FASE 4: PROCESSAMENTO E CLASSIFICAÇÃO                           │
│  Tempo: 30-60 minutos                                            │
└─────────────────────────────────────────────────────────────────┘
    │
    └─► python scripts/03_processar_vicinais.py
         │
         ├─► 4.1 FILTRO 1: Excluir Rodovias Principais
         │   └─► highway NOT IN (motorway, trunk, primary, secondary)
         │   └─► ref NOT LIKE 'BR-%' AND ref NOT LIKE 'SP-%'
         │
         ├─► 4.2 FILTRO 2: Selecionar Vias Menores
         │   └─► highway IN (tertiary, unclassified, residential, service, track)
         │   └─► service NOT IN (parking_aisle, driveway, alley)
         │
         ├─► 4.3 FILTRO 3: Separação Urbano/Rural
         │   └─► LEFT JOIN areas_urbanas_sp
         │   └─► WHERE areas_urbanas.gid IS NULL
         │   └─► Apenas vias RURAIS ✓
         │
         ├─► 4.4 FILTRO 4: Associação Municipal
         │   └─► JOIN municipios_sp ON ST_Intersects(via, municipio)
         │   └─► Atribuir cod_municipio e nome_municipio
         │
         ├─► 4.5 FILTRO 5: Comprimento Mínimo
         │   └─► WHERE ST_Length(geom::geography) > 200
         │   └─► Remover segmentos muito curtos
         │
         └─► 4.6 RESULTADO
             └─► TABELA: estradas_vicinais_municipais_sp ✓
             └─► TABELA: estatisticas_municipios ✓
             └─► CSV: estatisticas_municipios.csv ✓
             └─► CSV: top20_municipios.csv ✓

┌─────────────────────────────────────────────────────────────────┐
│  FASE 5: ANÁLISE E VISUALIZAÇÃO                                  │
│  Tempo: 10-20 minutos                                            │
└─────────────────────────────────────────────────────────────────┘
    │
    └─► python scripts/06_visualizacao.py
         │
         ├─► 5.1 Mapa Estado Completo
         │   └─► Plotar municípios + vicinais
         │   └─► PNG: mapa_estado_vicinais.png (300 DPI) ✓
         │
         ├─► 5.2 Mapa Densidade Municipal
         │   └─► Coroplético por densidade (km/km²)
         │   └─► PNG: mapa_densidade_municipal.png ✓
         │
         ├─► 5.3 Gráfico Top 20
         │   └─► Barras horizontais
         │   └─► PNG: grafico_top20_municipios.png ✓
         │
         ├─► 5.4 Distribuição por Tipo
         │   └─► Barras + Pizza
         │   └─► PNG: grafico_distribuicao_highway.png ✓
         │
         └─► 5.5 Histograma Extensão
             └─► Distribuição municipal
             └─► PNG: histograma_extensao_municipal.png ✓

┌─────────────────────────────────────────────────────────────────┐
│  FASE 6: VALIDAÇÃO (OPCIONAL)                                    │
│  Tempo: 2-3 dias                                                 │
└─────────────────────────────────────────────────────────────────┘
    │
    ├─► 6.1 Validação Espacial
    │   └─► Verificar conectividade da rede
    │   └─► Checar geometrias inválidas
    │   └─► Visualizar no QGIS
    │
    ├─► 6.2 Validação Estatística
    │   └─► Análise de distribuição
    │   └─► Outliers e anomalias
    │   └─► Correlação com população/PIB
    │
    └─► 6.3 Validação com Dados Reais
        └─► Comparar com DER-SP (se disponível)
        └─► Imagens de satélite (Google Earth)
        └─► Conhecimento local

┌─────────────────────────────────────────────────────────────────┐
│  FASE 7: ARTIGO CIENTÍFICO                                       │
│  Tempo: 5-10 dias                                                │
└─────────────────────────────────────────────────────────────────┘
    │
    ├─► 7.1 Preencher Resultados
    │   └─► Inserir dados reais (extensão, distribuição, etc.)
    │   └─► Adicionar tabelas e figuras geradas
    │   └─► Descrever padrões encontrados
    │
    ├─► 7.2 Desenvolver Discussão
    │   └─► Interpretar resultados
    │   └─► Comparar com literatura
    │   └─► Discutir limitações
    │
    ├─► 7.3 Completar Bibliografia
    │   └─► Buscar artigos sobre OSM
    │   └─► Referências sobre estradas vicinais
    │   └─► Literatura sobre SIG e redes
    │
    ├─► 7.4 Revisar Texto
    │   └─► Linguagem científica
    │   └─► Coerência argumentativa
    │   └─► Formatação ABNT/padrão do journal
    │
    └─► 7.5 Gerar PDF
        └─► pandoc artigo_estradas_vicinais.md -o artigo.pdf
        └─► Ou: Markdown PDF (VS Code)
        └─► ARTIGO FINAL ✓ (25-35 páginas)

┌─────────────────────────────────────────────────────────────────┐
│  PRODUTOS FINAIS                                                 │
└─────────────────────────────────────────────────────────────────┘

📊 DADOS:
   ├─► Banco PostgreSQL/PostGIS completo
   │   └─► estradas_vicinais_municipais_sp (tabela principal)
   │   └─► estatisticas_municipios (agregações)
   │
   └─► Arquivos CSV exportados
       └─► Estatísticas por município
       └─► Top 20 ranking

📈 VISUALIZAÇÕES:
   └─► 5 figuras em alta resolução (300 DPI):
       ├─► Mapa do estado
       ├─► Mapa de densidade
       ├─► Gráfico ranking
       ├─► Distribuição por tipo
       └─► Histograma

📄 ARTIGO:
   └─► artigo_estradas_vicinais.pdf (25-35 páginas)
       ├─► Metodologia completa e reproduzível
       ├─► Resultados quantitativos e espaciais
       ├─► Discussão científica
       └─► Código-fonte documentado

💻 CÓDIGO:
   └─► Scripts Python completos e documentados
   └─► Queries SQL otimizadas
   └─► Reproduzível e open-source

┌─────────────────────────────────────────────────────────────────┐
│  TIMELINE ESTIMADO                                               │
└─────────────────────────────────────────────────────────────────┘

Dia 1:     Setup + Download          (2-3 horas)
Dia 2:     Importação OSM            (2-4 horas)
Dia 3:     Processamento             (2-3 horas)
Dia 4-5:   Análise e Validação       (1-2 dias)
Dia 6-10:  Redação do Artigo         (5 dias)
Dia 11:    Revisão e PDF Final       (1 dia)

TOTAL: ~11 dias de trabalho efetivo

┌─────────────────────────────────────────────────────────────────┐
│  MÉTRICAS DE SUCESSO                                             │
└─────────────────────────────────────────────────────────────────┘

✓ Vicinais identificadas:        5.000 - 15.000 segmentos
✓ Extensão total mapeada:        30.000 - 80.000 km
✓ Cobertura municipal:           ~600-645 municípios (93-100%)
✓ Artigo científico:             25-35 páginas formatadas
✓ Figuras de qualidade:          300 DPI, prontas para publicação
✓ Código reproduzível:           100% documentado
✓ Pronto para submissão:         Journal de Geoprocessamento/SIG

┌─────────────────────────────────────────────────────────────────┐
│  ✅ STATUS: PRONTO PARA EXECUÇÃO                                 │
└─────────────────────────────────────────────────────────────────┘
```

---

## 🎯 COMEÇAR AGORA

```powershell
# Passo 1: Instalar dependências
python instalar_dependencias.py

# Passo 2: Baixar dados
python scripts/01_download_dados.py

# Passo 3: Seguir INICIO_RAPIDO.md
```

**Documentação completa:** `INICIO_RAPIDO.md` 🚀
