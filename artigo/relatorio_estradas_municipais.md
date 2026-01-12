# Relatório Técnico: Mapeamento de Estradas Municipais no Estado de São Paulo

**Projeto:** Identificação e Análise de Acessibilidade da Malha Viária Municipal  
**Data:** Dezembro de 2025

---

## Sumário Executivo

Este relatório apresenta os resultados do mapeamento da rede de estradas municipais do Estado de São Paulo utilizando dados colaborativos do OpenStreetMap (OSM). O estudo identificou **125.944 segmentos** viários totalizando **166.428 km** de estradas sob responsabilidade municipal — extensão 7,5 vezes maior que a malha rodoviária estadual do DER-SP (22 mil km). A análise de acessibilidade processou **37.564 rotas** entre sedes municipais, percorrendo **2.146.317 km** simulados com tempo médio de viagem de **68,6 minutos**. Os segmentos foram hierarquizados em cinco classes de importância, permitindo identificar trechos prioritários para investimentos em manutenção e pavimentação.

---

## Contexto e Motivação

As estradas municipais constituem a base capilar do sistema viário brasileiro, conectando áreas rurais e comunidades isoladas aos eixos rodoviários de maior hierarquia. No Estado de São Paulo, com 645 municípios e expressiva produção agropecuária, essa malha viária é essencial para o escoamento da produção e a mobilidade das populações interioranas.

Apesar de sua importância, não existe uma base cartográfica oficial consolidada que integre a malha viária municipal paulista. Enquanto rodovias federais e estaduais contam com inventários mantidos pelo DNIT e DER-SP, as estradas municipais encontram-se fragmentadas em cadastros locais heterogêneos, frequentemente desatualizados ou inexistentes. Esta lacuna informacional motivou o presente estudo, que utiliza dados do OpenStreetMap como fonte alternativa para construção de uma base unificada.

O OSM é uma plataforma colaborativa global de mapeamento com cobertura superior a 80% da malha viária mundial. No Brasil, apresenta mapeamento detalhado que inclui estradas rurais e acessos locais tipicamente ausentes em bases oficiais. Embora o OSM não possua categoria específica para "estrada municipal", seus atributos permitem inferir, por critérios objetivos, quais segmentos correspondem à responsabilidade municipal.

---

## Metodologia

O estudo abrangeu todo o Estado de São Paulo (645 municípios, 248.219 km²) e utilizou três fontes principais: rede viária do OpenStreetMap (arquivo PBF da região Sudeste, novembro/2025), limites municipais do IBGE (2024) e malha rodoviária do DER-SP para validação e exclusão de rodovias estaduais e federais.

O processamento foi implementado em Python 3.12 com as bibliotecas geopandas, osmium, shapely e networkx, utilizando PostgreSQL/PostGIS como banco de dados espacial. A classificação das estradas municipais seguiu cinco regras sequenciais: seleção de vias de menor hierarquia (tertiary, unclassified, track); exclusão de vias urbanas por análise de nomenclatura; remoção de rodovias estaduais e federais por código (BR-, SP-) e por buffer espacial de 50m sobre a malha DER-SP; filtro de comprimento mínimo de 200m; e recorte aos limites do estado.

Para análise de acessibilidade, foi construída matriz origem-destino entre as 645 sedes municipais com raio máximo de 50 km, gerando 37.564 pares. O cálculo de rotas utilizou o algoritmo de Dijkstra sobre a rede viária integrada (estradas municipais + malha DER-SP), com velocidades diferenciadas por tipo de via: 100 km/h para rodovias pavimentadas, 60 km/h para vias terciárias, 40 km/h para vias não classificadas e 30 km/h para caminhos rurais. A hierarquização dos segmentos baseou-se na frequência de utilização nas rotas, classificando-os em cinco níveis pelo método de quantis.

---

## Resultados

### Malha Municipal Identificada

A metodologia identificou uma rede expressiva de estradas municipais distribuída por todo o território paulista:

| Métrica | Valor |
|---------|-------|
| Extensão total | 166.428 km |
| Número de segmentos | 125.944 |
| Comprimento médio por segmento | 1.321 m |
| Extensão média por município | 258 km |

A distribuição por tipo de via confirma o perfil esperado de estradas rurais: 60,2% são classificadas como *unclassified* (estradas públicas sem hierarquia definida), 34,2% como *track* (acessos rurais e caminhos agrícolas) e 5,6% como *tertiary* (ligações entre localidades menores).

Quanto ao pavimento, considerando os segmentos com informação disponível, aproximadamente 97% das estradas municipais são não pavimentadas (terra, cascalho ou solo natural), enquanto apenas 3% possuem revestimento asfáltico. Este dado evidencia a demanda de investimentos em infraestrutura viária rural.

### Análise de Rotas

O cálculo de rotas sobre a rede integrada gerou resultados que caracterizam os padrões de deslocamento territorial:

| Métrica | Valor |
|---------|-------|
| Rotas calculadas | 37.564 |
| Distância total percorrida | 2.146.317 km |
| Distância média por rota | 57,14 km |
| Distância máxima | 478,07 km |
| Tempo médio por rota | 68,6 minutos |
| Tempo máximo | 9,56 horas |

A maioria das rotas (54,9%) concentra-se entre 20 e 100 km, correspondendo a deslocamentos regionais típicos de atividades econômicas e pendulares. Rotas acima de 200 km representam apenas 2,4% do total, indicando que a maioria das conexões intermunicipais ocorre em escala regional.

### Hierarquização Viária

Os segmentos foram classificados em cinco níveis de importância com base na frequência de utilização:

| Classe | Importância | Rotas | Percentual |
|--------|-------------|-------|------------|
| A | Muito Alta | 7.502 | 20,0% |
| B | Alta | 7.504 | 20,0% |
| C | Média | 7.502 | 20,0% |
| D | Baixa | 7.504 | 20,0% |
| E | Muito Baixa | 7.552 | 20,1% |

Os segmentos das classes A e B (40% do total) concentram os maiores fluxos simulados e representam candidatos prioritários para investimentos em manutenção e pavimentação.

---

## Discussão

Os resultados revelam dimensão significativa da malha municipal paulista, que supera em 7,5 vezes a extensão da rede estadual. Esta proporção é consistente com dados nacionais que indicam as estradas municipais como mais de 80% da malha viária brasileira. A extensão média de 258 km por município implica responsabilidades expressivas para as administrações locais, muitas com recursos limitados para gestão viária.

O perfil predominantemente não pavimentado (97%) evidencia o desafio da infraestrutura rural e aponta demandas significativas de investimento. A hierarquização funcional desenvolvida oferece critério objetivo para priorização: os segmentos de classes A e B, por concentrarem maior fluxo de deslocamentos, maximizam o retorno social de investimentos em melhoria da infraestrutura.

A capacidade de calcular rotas e matrizes origem-destino viabiliza aplicações em logística agrícola (otimização do escoamento da produção), transporte escolar rural, serviços de saúde (acessibilidade e rotas de ambulâncias) e distribuição de insumos. A base gerada constitui ferramenta prática para planejamento territorial e gestão de infraestrutura.

As principais limitações referem-se à heterogeneidade de cobertura do OSM (áreas metropolitanas melhor mapeadas que regiões remotas), dificuldade em distinguir vias municipais de estaduais não codificadas, e velocidades estimadas que podem não refletir condições reais de trafegabilidade.

---

## Conclusões

O estudo demonstrou a viabilidade de construir base cartográfica unificada da malha viária municipal paulista a partir de dados colaborativos do OpenStreetMap. Os principais resultados são:

- **166.428 km** de estradas municipais identificadas em **125.944 segmentos**
- **97%** da malha é não pavimentada, evidenciando demanda de investimentos
- **37.564 rotas** calculadas com distância média de **57 km** e tempo médio de **69 minutos**
- Hierarquização em **5 classes** permite priorizar **40%** dos trechos mais estratégicos

O dataset gerado está disponível em formato GeoPackage para uso em pesquisas e políticas públicas, constituindo subsídio relevante para planejamento territorial, gestão de infraestrutura viária e estudos de acessibilidade rural em escala estadual.

---

## Produtos Gerados

| Arquivo | Formato | Descrição |
|---------|---------|-----------|
| vicinais_sp.gpkg | GeoPackage | Malha de estradas municipais (125.944 segmentos) |
| ROTAS_SP1.shp | Shapefile | Rotas calculadas (37.564 trajetos) |
| hierarquia_rotas.gpkg | GeoPackage | Segmentos hierarquizados (classes A-E) |
| SEDE_50_AU_pontos.gpkg | GeoPackage | Pontos de origem-destino |

---

**Elaboração:** [A definir]  
**Contato:** [A definir]
