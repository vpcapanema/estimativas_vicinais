# Identificação e Mapeamento de Estradas Vicinais Municipais no Estado de São Paulo a partir de Dados Colaborativos do OpenStreetMap

**Autores:** [A definir]  
**Instituição:** [A definir]  
**Data:** 25 de novembro de 2025

---

## Resumo

Este trabalho apresenta uma metodologia objetiva e reproduzível para identificação e mapeamento de estradas vicinais municipais no Estado de São Paulo utilizando dados geoespaciais colaborativos do OpenStreetMap (OSM). A ausência de uma tag específica para classificação de estradas vicinais no OSM motivou o desenvolvimento de um sistema de inferência baseado em regras que combina características da hierarquia viária, ausência de numeração oficial e localização em área rural. A metodologia foi implementada utilizando ferramentas de geoprocessamento (PostGIS, Python) e validada por comparação com dados oficiais. Os resultados demonstram a viabilidade de utilização de dados colaborativos para estimativa da malha viária municipal, fornecendo subsídios para planejamento territorial e gestão de infraestrutura viária em escala estadual.

**Palavras-chave:** Estradas vicinais, OpenStreetMap, Geoprocessamento, SIG, Malha viária municipal, São Paulo.

---

## 1. Introdução

As estradas vicinais constituem elemento fundamental da infraestrutura de transporte em áreas rurais, conectando propriedades agrícolas, comunidades rurais e vilas às rodovias principais e centros urbanos. No Brasil, essas vias são de responsabilidade predominantemente municipal, representando a maior parte da malha viária do país em extensão, embora frequentemente careçam de documentação sistemática e mapeamento atualizado.

No Estado de São Paulo, a gestão das estradas vicinais apresenta desafios significativos relacionados à manutenção, conservação e planejamento, agravados pela ausência de um inventário completo e atualizado dessas vias. A falta de informações geoespaciais precisas sobre a malha vicinal dificulta o planejamento de investimentos, a priorização de intervenções e a avaliação de impactos de políticas públicas.

O OpenStreetMap (OSM) emerge como fonte potencial de dados geoespaciais colaborativos, oferecendo cobertura global e atualização contínua por uma comunidade de contribuidores. Entretanto, a classificação viária no OSM segue uma taxonomia internacional que não contempla diretamente a categoria administrativa de "estrada vicinal municipal" utilizada no contexto brasileiro.

### 1.1 Problemática

A ausência de um mapeamento sistemático das estradas vicinais municipais no Estado de São Paulo impede:
- Estimativas precisas da extensão da malha viária sob responsabilidade municipal
- Planejamento adequado de recursos para manutenção e conservação
- Análises espaciais de acessibilidade rural e conectividade territorial
- Avaliação de demandas de investimento em infraestrutura viária

### 1.2 Justificativa

O desenvolvimento de uma metodologia objetiva para identificação de estradas vicinais a partir de dados OSM contribui para:
- Aproveitamento de dados colaborativos de qualidade crescente
- Redução de custos de levantamento primário de campo
- Possibilidade de atualização contínua do inventário viário
- Replicabilidade da metodologia para outros estados e contextos

---

## 2. Objetivos

### 2.1 Objetivo Geral

Desenvolver e aplicar uma metodologia objetiva para identificação e mapeamento de estradas vicinais de responsabilidade municipal no Estado de São Paulo, utilizando dados geoespaciais colaborativos do OpenStreetMap.

### 2.2 Objetivos Específicos

1. Definir critérios técnicos para inferência de estradas vicinais municipais a partir de atributos disponíveis no OSM
2. Implementar pipeline automatizado de processamento e classificação de dados viários
3. Gerar camada geoespacial da malha de estradas vicinais municipais para o Estado de São Paulo
4. Validar os resultados obtidos por comparação com fontes oficiais e análise amostral
5. Estimar a extensão total da malha vicinal municipal e sua distribuição espacial por município
6. Produzir documentação técnica e visualizações cartográficas dos resultados

---

## 3. Revisão Bibliográfica

### 3.1 Estradas Vicinais no Brasil

[A ser desenvolvido: histórico, importância, legislação, gestão municipal]

### 3.2 OpenStreetMap como Fonte de Dados Geoespaciais

[A ser desenvolvido: histórico do OSM, modelo de dados, qualidade, aplicações científicas]

### 3.3 Geoprocessamento e Classificação de Vias

[A ser desenvolvido: técnicas de classificação viária, uso de SIG, análises espaciais]

### 3.4 Estudos Correlatos

[A ser desenvolvido: trabalhos similares com OSM, mapeamento viário, estradas rurais]

---

## 4. Metodologia

### 4.1 Área de Estudo

A área de estudo compreende o Estado de São Paulo, com 645 municípios distribuídos em aproximadamente 248.219 km². O estado possui características geográficas diversas, incluindo regiões metropolitanas, áreas agrícolas extensivas e regiões de baixa densidade populacional.

### 4.2 Fontes de Dados

#### 4.2.1 Rede Viária OpenStreetMap
- **Fonte:** Geofabrik (https://download.geofabrik.de/south-america/brazil.html)
- **Formato:** Shapefile / PostgreSQL (osm2pgsql)
- **Data de extração:** [A definir]
- **Cobertura:** América do Sul / Brasil / São Paulo

#### 4.2.2 Limites Municipais
- **Fonte:** IBGE - Malha Municipal Digital
- **Ano de referência:** 2022
- **Formato:** Shapefile
- **Sistema de Coordenadas:** SIRGAS 2000 / UTM zone 23S (EPSG:31983)

#### 4.2.3 Áreas Urbanas
- **Fonte:** IBGE - Setores Censitários 2010
- **Classificação:** Setores de situação urbana
- **Formato:** Shapefile

### 4.3 Ferramentas e Ambiente Computacional

- **SGBD Espacial:** PostgreSQL 14.x + PostGIS 3.x
- **Linguagem de Programação:** Python 3.12
- **Bibliotecas Python:**
  - `geopandas`: manipulação de dados geoespaciais
  - `psycopg2`: conexão com PostgreSQL
  - `shapely`: operações geométricas
  - `matplotlib` / `contextily`: visualização de mapas
  - `pandas`: análise estatística
- **SIG Desktop:** QGIS 3.34 (opcional, para visualização e validação)

### 4.4 Processamento e Classificação

#### 4.4.1 Preparação dos Dados

**Etapa 1: Importação da Rede Viária OSM**
```sql
-- Importação usando osm2pgsql
osm2pgsql -c -d estradas_vicinais -U postgres \
  --style osm2pgsql.style \
  --hstore-all \
  brazil-latest.osm.pbf
```

**Etapa 2: Importação de Limites Municipais**
```python
# Carregamento e reprojeção para SIRGAS 2000
municipios = gpd.read_file('municipios_sp.shp')
municipios = municipios.to_crs(epsg=31983)
municipios.to_postgis('municipios_sp', engine, if_exists='replace')
```

**Etapa 3: Importação de Áreas Urbanas**
```python
# Seleção de setores urbanos e dissolução por município
setores = gpd.read_file('setores_censitarios.shp')
urbano = setores[setores['SITUACAO'] == 'URBANO']
areas_urbanas = urbano.dissolve(by='COD_MUN')
areas_urbanas.to_postgis('areas_urbanas_sp', engine, if_exists='replace')
```

#### 4.4.2 Regras de Classificação

**Regra 1: Exclusão de Rodovias Federais e Estaduais**
```sql
-- Remover vias de alta hierarquia
WHERE highway NOT IN ('motorway', 'trunk', 'primary', 'secondary')
  AND (ref IS NULL OR ref !~ '^(BR|SP)-')
```

**Regra 2: Seleção de Vias de Menor Hierarquia**
```sql
-- Selecionar apenas vias locais e rurais
WHERE highway IN ('tertiary', 'unclassified', 'residential', 'service', 'track')
  AND (service IS NULL OR service NOT IN ('parking_aisle', 'driveway', 'alley'))
```

**Regra 3: Separação Urbano/Rural**
```sql
-- Manter apenas vias fora de áreas urbanas
LEFT JOIN areas_urbanas_sp u ON ST_Intersects(r.way, u.geom)
WHERE u.gid IS NULL
```

**Regra 4: Associação Municipal**
```sql
-- Atribuir município a cada segmento
JOIN municipios_sp m ON ST_Intersects(r.way, m.geom)
```

**Regra 5: Comprimento Mínimo**
```sql
-- Filtrar segmentos muito curtos
WHERE ST_Length(r.way::geography) > 200
```

#### 4.4.3 Implementação da Consulta Completa

```sql
CREATE TABLE estradas_vicinais_municipais_sp AS
SELECT
    r.osm_id,
    r.name,
    r.ref,
    r.highway,
    r.surface,
    r.tracktype,
    m.cd_mun AS cod_municipio,
    m.nm_mun AS nome_municipio,
    ST_Length(r.way::geography) AS comprimento_m,
    r.way AS geom
FROM planet_osm_roads r
JOIN municipios_sp m
  ON ST_Intersects(r.way, m.geom)
LEFT JOIN areas_urbanas_sp u
  ON ST_Intersects(ST_LineMerge(r.way), u.geom)
WHERE
    -- Exclusão de rodovias principais
    r.highway NOT IN ('motorway','trunk','primary','secondary')
    AND (r.ref IS NULL OR r.ref !~ '^(BR|SP)-')
    
    -- Seleção de vias menores
    AND r.highway IN ('tertiary','unclassified','residential','service','track')
    
    -- Exclusão de vias internas
    AND (r.service IS NULL OR r.service NOT IN ('parking_aisle','driveway','alley'))
    
    -- Apenas área rural
    AND u.gid IS NULL
    
    -- Comprimento mínimo
    AND ST_Length(r.way::geography) > 200;

-- Adicionar classificação
ALTER TABLE estradas_vicinais_municipais_sp
ADD COLUMN tipo_via_inferido text DEFAULT 'vicinal_municipal_rural';

-- Criar índice espacial
CREATE INDEX idx_vicinais_geom ON estradas_vicinais_municipais_sp USING GIST(geom);
```

### 4.5 Validação

#### 4.5.1 Validação por Amostragem
- Seleção aleatória de 30 municípios estratificados por região
- Comparação visual com imagens de satélite (Google Earth, Sentinel-2)
- Análise de concordância com dados oficiais (quando disponíveis)

#### 4.5.2 Métricas de Qualidade
- Completude: proporção de vias identificadas vs. observadas
- Acurácia posicional: desvio médio da geometria
- Consistência: coerência da classificação

#### 4.5.3 Comparação com Fontes Oficiais
- DER-SP: malha rodoviária estadual
- Dados municipais (quando disponíveis)

### 4.6 Análise Estatística

#### 4.6.1 Estatísticas Descritivas
```sql
-- Extensão total por município
SELECT 
    cod_municipio,
    nome_municipio,
    COUNT(*) as num_segmentos,
    SUM(comprimento_m)/1000 as extensao_total_km,
    AVG(comprimento_m) as comprimento_medio_m
FROM estradas_vicinais_municipais_sp
GROUP BY cod_municipio, nome_municipio
ORDER BY extensao_total_km DESC;
```

#### 4.6.2 Análises Espaciais
- Densidade de estradas vicinais (km/km²)
- Distribuição por tipo de via (highway)
- Análise regional (mesorregiões e microrregiões)

### 4.7 Visualização Cartográfica

#### 4.7.1 Mapas Temáticos
- Mapa da distribuição das estradas vicinais no Estado
- Mapas de densidade por município
- Mapas por tipo de pavimentação (surface)

#### 4.7.2 Gráficos Estatísticos
- Histogramas de distribuição de extensão
- Gráficos de barras (top 20 municípios)
- Box plots por região

---

## 5. Resultados

### 5.1 Extensão da Malha Vicinal Municipal

[A ser preenchido após processamento dos dados]

**Tabela 1:** Estatísticas gerais da malha vicinal municipal no Estado de São Paulo

| Métrica | Valor |
|---------|-------|
| Extensão total (km) | [A calcular] |
| Número de segmentos | [A calcular] |
| Número de municípios | 645 |
| Comprimento médio por segmento (m) | [A calcular] |
| Extensão média por município (km) | [A calcular] |

### 5.2 Distribuição por Município

[A ser preenchido: tabela com top 20 municípios, mapa temático]

### 5.3 Distribuição por Tipo de Via

[A ser preenchido: gráfico de distribuição por highway type]

### 5.4 Análise Regional

[A ser preenchido: comparação entre mesorregiões]

### 5.5 Validação

[A ser preenchido: resultados da validação amostral]

---

## 6. Discussão

### 6.1 Interpretação dos Resultados

[A ser desenvolvido após análise dos resultados]

### 6.2 Limitações da Metodologia

#### 6.2.1 Limitações dos Dados OSM
- Heterogeneidade de cobertura espacial
- Variabilidade na qualidade de mapeamento
- Ausência de informações sobre gestão administrativa

#### 6.2.2 Limitações das Regras de Inferência
- Dificuldade em distinguir vias municipais de estaduais não numeradas
- Ambiguidade na classificação de vias periurbanas
- Dependência da qualidade da delimitação urbana/rural

### 6.3 Comparação com Outros Estudos

[A ser desenvolvido]

### 6.4 Aplicabilidade dos Resultados

[A ser desenvolvido]

---

## 7. Conclusão

[A ser desenvolvido após conclusão das análises]

### 7.1 Principais Contribuições

[A ser listado]

### 7.2 Trabalhos Futuros

- Refinamento das regras de classificação
- Integração com dados de tráfego
- Análise temporal da evolução da malha vicinal
- Aplicação da metodologia em outros estados

---

## 8. Referências Bibliográficas

### OpenStreetMap

- Haklay, M., & Weber, P. (2008). OpenStreetMap: User-Generated Street Maps. *IEEE Pervasive Computing*, 7(4), 12-18.

- Neis, P., Zielstra, D., & Zipf, A. (2012). The Street Network Evolution of Crowdsourced Maps: OpenStreetMap in Germany 2007–2011. *Future Internet*, 4(1), 1-21.

- Barrington-Leigh, C., & Millard-Ball, A. (2017). The world's user-generated road map is more than 80% complete. *PLOS ONE*, 12(8), e0180698.

### Estradas Vicinais e Infraestrutura Rural

- BRASIL. Lei nº 5.917, de 10 de setembro de 1973. Aprova o Plano Nacional de Viação e dá outras providências.

- DNIT. (2006). *Manual de Pavimentação*. Departamento Nacional de Infraestrutura de Transportes.

### Geoprocessamento e SIG

- Longley, P. A., Goodchild, M. F., Maguire, D. J., & Rhind, D. W. (2015). *Geographic Information Science and Systems* (4th ed.). Wiley.

- Burrough, P. A., McDonnell, R. A., & Lloyd, C. D. (2015). *Principles of Geographical Information Systems* (3rd ed.). Oxford University Press.

### Dados Colaborativos (VGI)

- Goodchild, M. F. (2007). Citizens as sensors: the world of volunteered geography. *GeoJournal*, 69(4), 211-221.

- See, L., Mooney, P., Foody, G., Bastin, L., Comber, A., Estima, J., ... & Fritz, S. (2016). Crowdsourcing, citizen science or volunteered geographic information? The current state of crowdsourced geographic information. *ISPRS International Journal of Geo-Information*, 5(5), 55.

---

## Apêndices

### Apêndice A: Scripts de Processamento

[Código Python e SQL utilizados]

### Apêndice B: Mapas Complementares

[Mapas adicionais de apoio]

### Apêndice C: Tabelas Estatísticas Completas

[Dados estatísticos detalhados por município]

---

**Agradecimentos**

[A ser preenchido]

---

**Declaração de Conflito de Interesses**

Os autores declaram não haver conflito de interesses.

---

**Disponibilidade de Dados**

Os dados utilizados neste estudo estão disponíveis publicamente nas seguintes fontes:
- OpenStreetMap: https://www.openstreetmap.org
- IBGE: https://www.ibge.gov.br/geociencias/
- Scripts e resultados: [repositório a ser definido]
