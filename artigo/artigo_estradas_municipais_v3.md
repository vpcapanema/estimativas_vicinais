# Identificação, Mapeamento e Análise de Acessibilidade de Estradas Municipais no Estado de São Paulo a partir de Dados Colaborativos do OpenStreetMap

**Autores:** [A definir]  
**Instituição:** [A definir]  
**Data:** Dezembro de 2025

---

## Resumo

Este trabalho apresenta uma metodologia objetiva e reproduzível para identificação, mapeamento e análise de acessibilidade de estradas municipais no Estado de São Paulo utilizando dados geoespaciais colaborativos do OpenStreetMap (OSM). A ausência de uma base cartográfica oficial consolidada que integre a malha viária dos 645 municípios paulistas motivou o desenvolvimento de um sistema de inferência baseado em regras que combina características da hierarquia viária, ausência de codificação oficial de rodovias estaduais e federais, e exclusão de vias urbanas. A metodologia foi implementada utilizando ferramentas de geoprocessamento (PostGIS, Python, osmium) e validada por comparação com a malha rodoviária oficial do DER-SP. Os resultados identificaram **125.944 segmentos** de estradas municipais totalizando **166.428 km** de extensão. Adicionalmente, foi realizada análise de acessibilidade territorial através do cálculo de **37.564 rotas** entre pares de origem-destino, totalizando **2.146.317 km** de percursos simulados, com tempo médio de viagem de **68,6 minutos**. A hierarquização das rotas por frequência de utilização permitiu classificar os segmentos viários em cinco níveis de importância, subsidiando a priorização de investimentos. O dataset gerado constitui subsídio relevante para planejamento territorial, gestão de infraestrutura viária e estudos de logística agrícola em escala estadual.

**Palavras-chave:** Estradas municipais, OpenStreetMap, Geoprocessamento, Análise de rotas, Acessibilidade rural, Hierarquização viária, São Paulo.

---

## 1. Introdução

As estradas municipais representam um componente essencial da infraestrutura de transportes de qualquer território, constituindo a base capilar que viabiliza a conexão entre áreas rurais, comunidades isoladas e os eixos rodoviários de maior hierarquia. Embora frequentemente negligenciadas nas políticas públicas e nos investimentos em infraestrutura, essas vias desempenham papel estratégico na composição do sistema rodoviário como um todo, funcionando como artérias alimentadoras que garantem a fluidez dos deslocamentos de pessoas e mercadorias desde sua origem até os grandes corredores de transporte. Sem uma rede municipal bem estruturada e conservada, mesmo rodovias estaduais e federais de alto padrão técnico têm sua eficiência comprometida, uma vez que a acessibilidade aos territórios produtivos e às populações rurais depende fundamentalmente dessas conexões de última milha.

No Estado de São Paulo, a relevância das estradas municipais assume dimensão ainda mais expressiva em função das características socioeconômicas e territoriais da unidade federativa. Com 645 municípios distribuídos em aproximadamente 248 mil km², o estado concentra a maior economia do país, com expressiva produção agropecuária no interior e uma rede logística complexa que demanda integração eficiente entre os diferentes modais e níveis hierárquicos do sistema viário. A malha de estradas municipais paulistas conecta propriedades rurais produtoras de commodities agrícolas, agroindústrias, cooperativas e centros de distribuição às rodovias estaduais administradas pelo DER-SP e às rodovias federais, configurando um sistema interdependente onde a qualidade do acesso local impacta diretamente a competitividade econômica e a qualidade de vida das populações interioranas.

A importância de estudar as estradas municipais transcende o âmbito local e se insere em discussões de escala global sobre desenvolvimento territorial, segurança alimentar e mudanças climáticas. Em contextos locais, o conhecimento detalhado da malha viária municipal permite aos gestores públicos planejar investimentos de manutenção e pavimentação, identificar gargalos logísticos que encarecem o escoamento da produção, mapear comunidades com déficit de acessibilidade e priorizar intervenções que maximizem o benefício social dos recursos disponíveis. Em escala regional e global, a análise sistemática dessas redes viárias contribui para a compreensão dos padrões de ocupação territorial, para estudos de conectividade rural em países em desenvolvimento e para a modelagem de cadeias logísticas do agronegócio que abastecem mercados internacionais.

Contudo, o estudo das estradas municipais em perspectiva ampla — seja estadual, nacional ou comparativa entre países — esbarra em um desafio fundamental: a ausência de uma base cartográfica consolidada e unificada que represente a totalidade dessas vias. Diferentemente das rodovias federais e estaduais, que contam com inventários oficiais mantidos pelos órgãos gestores responsáveis (DNIT e DERs estaduais), as estradas municipais encontram-se fragmentadas em cadastros locais heterogêneos, frequentemente desatualizados, incompletos ou mesmo inexistentes. No Estado de São Paulo, não há um levantamento oficial que integre a malha viária dos 645 municípios em uma base georreferenciada padronizada, o que inviabiliza análises agregadas, comparações intermunicipais e o planejamento coordenado de investimentos em escala estadual.

Nesse contexto, o OpenStreetMap (OSM) emerge como uma fonte potencial de dados geoespaciais capaz de preencher essa lacuna informacional. Trata-se de uma plataforma colaborativa global de mapeamento, mantida por uma comunidade de milhões de voluntários que contribuem continuamente com informações geográficas de todo o planeta. No Brasil, o OSM apresenta cobertura expressiva da malha viária, incluindo estradas rurais e acessos locais que dificilmente figuram em bases oficiais. A natureza aberta e padronizada dos dados, aliada à disponibilidade de ferramentas de extração e processamento, torna o OSM uma alternativa viável para a construção de uma base unificada de estradas municipais. Embora a plataforma não contemple uma categoria administrativa específica para "estrada municipal" em sua taxonomia internacional, os atributos disponíveis — como tipo de via, presença de pavimentação, ausência de codificação oficial e localização fora de perímetros urbanos — permitem inferir, por meio de critérios objetivos, quais segmentos viários correspondem à malha de responsabilidade municipal.

Além da identificação da rede viária, a análise de acessibilidade territorial representa uma dimensão fundamental para a compreensão das dinâmicas de mobilidade rural. O cálculo de rotas entre pares de origem-destino, considerando sedes municipais e localidades rurais, permite avaliar a funcionalidade da rede viária e identificar os segmentos de maior importância estratégica para a conectividade territorial. A hierarquização dos trechos viários com base em sua frequência de utilização em rotas simuladas constitui ferramenta valiosa para orientar políticas de investimento e priorização de intervenções.

### 1.1 Problemática

A ausência de um mapeamento sistemático das estradas municipais no Estado de São Paulo impede:
- Estimativas precisas da extensão da malha viária sob responsabilidade municipal
- Planejamento adequado de recursos para manutenção e conservação
- Análises espaciais de acessibilidade rural e conectividade territorial
- Avaliação de demandas de investimento em infraestrutura viária
- Estudos comparativos entre municípios e regiões do estado
- Identificação de trechos prioritários para intervenção

### 1.2 Justificativa

O desenvolvimento de uma metodologia objetiva para identificação de estradas municipais e análise de acessibilidade a partir de dados OSM contribui para:
- Aproveitamento de dados colaborativos de qualidade crescente
- Redução de custos de levantamento primário de campo
- Possibilidade de atualização contínua do inventário viário
- Replicabilidade da metodologia para outros estados e contextos
- Identificação de trechos estratégicos para investimentos
- Subsidiar políticas públicas de infraestrutura rural

---

## 2. Objetivos

### 2.1 Objetivo Geral

Desenvolver e aplicar uma metodologia objetiva para identificação, mapeamento e análise de acessibilidade de estradas municipais no Estado de São Paulo, utilizando dados geoespaciais colaborativos do OpenStreetMap.

### 2.2 Objetivos Específicos

1. Definir critérios técnicos para inferência de estradas municipais a partir de atributos disponíveis no OSM
2. Implementar pipeline automatizado de processamento e classificação de dados viários
3. Gerar camada geoespacial da malha de estradas municipais para o Estado de São Paulo
4. Validar os resultados obtidos por comparação com fontes oficiais e análise amostral
5. Estimar a extensão total da malha municipal e sua distribuição espacial por município
6. Calcular matriz de rotas origem-destino entre sedes municipais e localidades
7. Hierarquizar os segmentos viários por frequência de utilização
8. Produzir documentação técnica e visualizações cartográficas dos resultados

---

## 3. Revisão Bibliográfica

### 3.1 Estradas Municipais no Brasil

As estradas municipais, também denominadas vicinais ou estradas rurais, constituem a parcela mais extensa da malha viária brasileira. Segundo dados do Sistema Nacional de Viação (SNV), enquanto as rodovias federais somam aproximadamente 76 mil km e as estaduais cerca de 260 mil km, as estradas municipais ultrapassam 1,3 milhão de quilômetros, representando mais de 80% da extensão total da rede viária do país (DNIT, 2023).

A gestão dessas vias é atribuição dos municípios, conforme estabelecido pela Constituição Federal de 1988 e regulamentado pelo Código de Trânsito Brasileiro. No entanto, a capacidade técnica e financeira para manutenção adequada varia significativamente entre os entes municipais, resultando em condições heterogêneas de trafegabilidade que impactam o escoamento da produção agrícola e a mobilidade das populações rurais.

No Estado de São Paulo, a expressiva produção agropecuária do interior — que inclui commodities como cana-de-açúcar, laranja, soja, café e pecuária — depende criticamente da qualidade das estradas municipais para acesso às propriedades rurais e escoamento até as unidades de beneficiamento e terminais de exportação.

### 3.2 OpenStreetMap como Fonte de Dados Geoespaciais

O OpenStreetMap (OSM) é um projeto colaborativo iniciado em 2004 com o objetivo de criar um mapa livre e editável do mundo. A plataforma opera sob modelo de crowdsourcing geográfico, permitindo que voluntários contribuam com dados geoespaciais por meio de mapeamento de campo, digitalização de imagens de satélite ou importação de bases públicas (Haklay & Weber, 2008).

Estudos demonstram que a cobertura viária do OSM atingiu nível de completude superior a 80% em escala global (Barrington-Leigh & Millard-Ball, 2017), com qualidade comparável ou superior a bases comerciais em diversas regiões. No Brasil, a comunidade OSM tem apresentado crescimento consistente, com mapeamento particularmente detalhado em áreas urbanas e crescente cobertura de regiões rurais.

A taxonomia de classificação viária do OSM utiliza a tag *highway* para categorizar vias segundo sua função e hierarquia, em escala que vai de *motorway* (autoestradas) a *track* (caminhos rurais). Essa classificação, embora não corresponda diretamente às categorias administrativas brasileiras (federal, estadual, municipal), permite inferências baseadas na combinação de atributos.

### 3.3 Análise de Redes e Acessibilidade

A análise de redes viárias constitui campo consolidado no planejamento de transportes e na geografia econômica. A teoria dos grafos fornece o arcabouço matemático para representação de redes de transporte, onde nós correspondem a interseções ou pontos de interesse e arestas representam os segmentos viários de conexão (Rodrigue et al., 2020). Métricas de centralidade, conectividade e acessibilidade permitem caracterizar a estrutura e o desempenho de redes viárias.

O cálculo de rotas ótimas entre pares de origem-destino utiliza algoritmos consagrados como Dijkstra e A*, que determinam o caminho de menor custo (distância, tempo ou custo generalizado) entre dois pontos da rede. A agregação de múltiplas rotas permite identificar os segmentos de maior frequência de utilização, subsidiando a hierarquização funcional da rede viária.

Estudos de acessibilidade rural têm demonstrado correlação significativa entre a qualidade da infraestrutura viária e indicadores socioeconômicos como produtividade agrícola, acesso a serviços públicos e renda domiciliar. A identificação de "gargalos" na rede viária — segmentos cuja precariedade compromete a conectividade regional — constitui informação estratégica para políticas de investimento.

### 3.4 Geoprocessamento e Classificação de Vias

O geoprocessamento oferece conjunto de técnicas para manipulação, análise e visualização de dados geoespaciais que viabilizam a identificação de padrões e a extração de informações a partir de bases cartográficas (Longley et al., 2015). No contexto da classificação viária, operações espaciais como buffer, interseção, diferença e dissolução permitem combinar diferentes camadas de informação para inferir atributos não explicitamente disponíveis.

A utilização de Sistemas de Informação Geográfica (SIG) para análise de redes viárias tem aplicações consolidadas em planejamento de transportes, logística e gestão territorial. Bancos de dados espaciais como PostGIS permitem executar consultas complexas que combinam critérios alfanuméricos e geométricos, possibilitando a implementação de regras de classificação reproduzíveis.

### 3.5 Estudos Correlatos

Diversos estudos têm utilizado dados OSM para análise de infraestrutura viária em diferentes contextos. Neis et al. (2012) analisaram a evolução da cobertura OSM na Alemanha, demonstrando crescimento exponencial e qualidade crescente dos dados. No contexto brasileiro, trabalhos recentes têm explorado o potencial do OSM para mapeamento de infraestrutura em áreas onde bases oficiais são escassas.

A identificação de estradas rurais a partir de dados colaborativos apresenta desafios específicos relacionados à menor densidade de contribuidores em áreas remotas e à ausência de padronização na classificação de vias de menor hierarquia. Este trabalho contribui para essa literatura ao propor metodologia específica para o contexto das estradas municipais paulistas, integrando identificação, análise de rotas e hierarquização funcional.

---

## 4. Metodologia

### 4.1 Área de Estudo

A área de estudo compreende o Estado de São Paulo, localizado na região Sudeste do Brasil (Figura 1). Com 645 municípios distribuídos em aproximadamente 248.219 km², o estado possui características geográficas diversas, incluindo regiões metropolitanas densamente urbanizadas, extensas áreas de produção agropecuária no interior e regiões de baixa densidade populacional.

![Figura 1 - Área de estudo: Estado de São Paulo com seus 645 municípios](figuras/fig01_area_estudo.png)

**Figura 1:** Área de estudo - Estado de São Paulo, Brasil. O estado possui 645 municípios e área total de 248.219 km².

### 4.2 Fontes de Dados

**Tabela 1:** Fontes de dados utilizadas no estudo

| Dado | Fonte | Formato | Data/Ano | Observações |
|------|-------|---------|----------|-------------|
| Rede viária | OpenStreetMap (Geofabrik) | PBF | Nov/2025 | Arquivo sudeste-latest.osm.pbf |
| Limites municipais | IBGE - Malha Municipal | Shapefile | 2024 | 645 municípios de SP |
| Malha rodoviária estadual | DER-SP | Shapefile | 2024 | Rodovias estaduais e federais delegadas |
| Áreas urbanas | IBGE - Áreas Urbanizadas | Shapefile | 2019 | Delimitação de perímetros urbanos |
| Sedes municipais | IBGE | CSV/Shapefile | 2024 | Coordenadas das sedes dos 645 municípios |

A rede viária OpenStreetMap foi obtida através do servidor Geofabrik, que disponibiliza extratos regionais atualizados da base OSM. O arquivo da região Sudeste contém aproximadamente 2,8 milhões de segmentos viários com a tag *highway*, incluindo todos os tipos de vias desde autoestradas até caminhos rurais.

Os limites municipais foram obtidos da base de malhas territoriais do IBGE, referência oficial para delimitação administrativa no Brasil. A malha rodoviária do DER-SP foi utilizada como referência para exclusão de rodovias estaduais e federais, garantindo que apenas vias de responsabilidade municipal fossem incluídas no resultado final.

### 4.3 Ferramentas e Ambiente Computacional

O processamento dos dados foi realizado utilizando PostgreSQL 14 com extensão espacial PostGIS 3.x como sistema gerenciador de banco de dados espacial. A linguagem de programação Python 3.12 foi empregada para automação dos fluxos de trabalho, com utilização das bibliotecas geopandas para manipulação de dados geoespaciais, psycopg2 para conexão com o banco de dados, shapely para operações geométricas, osmium para leitura de arquivos OSM no formato PBF, networkx para análise de grafos viários, além de matplotlib e contextily para geração de visualizações cartográficas. O software QGIS 3.34 foi utilizado como ferramenta complementar para visualização interativa e validação dos resultados.

### 4.4 Processamento e Classificação da Rede Viária

O processamento dos dados foi organizado em etapas sequenciais de preparação, filtragem e classificação. A primeira etapa consistiu na importação da rede viária OSM, realizada através da leitura do arquivo PBF (Protocol Buffer Binary Format) da região Sudeste do Brasil. Nesta etapa foram filtrados apenas os elementos do tipo *way* que possuíam a tag *highway*, indicativa de vias de circulação. Para cada segmento viário foram extraídos os atributos osm_id, highway, name, ref, surface, maxspeed e lanes, com conversão das coordenadas para geometria LineString no sistema de referência WGS84 (EPSG:4326).

A segunda etapa envolveu a importação dos limites municipais do IBGE, com reprojeção para o sistema SIRGAS 2000. Na terceira etapa foi carregada a malha rodoviária oficial do DER-SP, reprojetada de EPSG:31983 para EPSG:4326, sobre a qual foi criado um buffer de 50 metros para posterior exclusão espacial das rodovias estaduais e federais.

A classificação das estradas municipais seguiu um conjunto de regras aplicadas sequencialmente. A primeira regra selecionou apenas vias de menor hierarquia, incluindo os tipos *tertiary*, *unclassified* e *track*, e excluindo vias de alta hierarquia como *motorway*, *trunk*, *primary*, *secondary* e *residential*. A segunda regra promoveu a exclusão de vias urbanas, removendo segmentos cujos nomes continham termos indicativos de logradouros urbanos como "Rua", "Avenida" ou "Alameda", além de vias de serviço do tipo *driveway*, *parking_aisle* e *alley*.

A terceira regra realizou a exclusão de rodovias estaduais e federais por dois critérios: remoção de vias cujo atributo *ref* continha os prefixos "BR-" ou "SP-", e exclusão espacial de todos os segmentos que intersectavam o buffer de 50 metros criado ao redor da malha rodoviária do DER-SP. A quarta regra estabeleceu um comprimento mínimo de 200 metros para os segmentos, eliminando fragmentos muito curtos que tipicamente correspondem a acessos particulares ou erros de mapeamento. Por fim, a quinta regra realizou o recorte territorial, mantendo apenas os segmentos contidos nos limites do Estado de São Paulo.

### 4.5 Construção da Matriz Origem-Destino

Para a análise de acessibilidade territorial, foi construída uma matriz origem-destino (OD) considerando as sedes dos 645 municípios paulistas como pontos de referência. Os pontos de origem corresponderam às sedes municipais, enquanto os pontos de destino incluíram as mesmas sedes municipais, configurando uma análise de conectividade intermunicipal. A fim de limitar o escopo computacional e priorizar análises regionais relevantes, foram aplicados filtros de distância euclidiana máxima entre pares OD.

A matriz OD foi construída em diferentes configurações de raio de abrangência, permitindo análises em múltiplas escalas territoriais. A configuração principal adotou raio de 50 km para conexões de curta distância, gerando um conjunto de 53.049 pares OD. Adicionalmente, foram testados raios de 30 km (análise local) e 100 km (análise regional), gerando respectivamente 53.049 e 442.077 pares potenciais. A exclusão de áreas urbanas consolidadas da matriz permitiu focalizar a análise nas conexões que efetivamente dependem da malha de estradas municipais.

**Tabela 2:** Configurações da matriz origem-destino

| Configuração | Raio máximo | Pares OD gerados | Aplicação |
|--------------|-------------|------------------|-----------|
| Local | 30 km | 53.049 | Conexões de curta distância |
| Regional | 50 km | 135.518 | Análise principal |
| Ampla | 100 km | 442.077 | Conectividade regional |

### 4.6 Cálculo de Rotas

O cálculo de rotas entre os pares origem-destino foi realizado utilizando a rede viária integrada, que combina a malha de estradas municipais identificada com a rede de rodovias estaduais e federais do DER-SP. Esta integração é essencial para representar o padrão real de deslocamentos, onde viagens entre municípios frequentemente utilizam tanto vias locais quanto rodovias de maior hierarquia.

A rede viária foi convertida em um grafo direcionado onde cada segmento viário corresponde a uma aresta com atributos de custo baseados em distância e velocidade estimada. As velocidades foram atribuídas segundo o tipo de via: 100 km/h para rodovias estaduais e federais pavimentadas (*primary* e *secondary*), 60 km/h para vias *tertiary*, 40 km/h para vias *unclassified* e 30 km/h para vias tipo *track* (caminhos rurais não pavimentados). Estes valores refletem condições típicas de trafegabilidade nas diferentes categorias de vias.

O algoritmo de Dijkstra foi empregado para determinação do caminho de menor tempo entre cada par OD, considerando a topologia da rede e as velocidades atribuídas. Para cada rota calculada foram registrados: identificadores de origem e destino, distância total percorrida, tempo estimado de viagem e sequência de segmentos utilizados.

O processamento foi implementado em Python utilizando a biblioteca networkx para representação do grafo e cálculo de caminhos mínimos. O processamento de 37.564 rotas foi realizado em lotes para otimização de memória, com persistência dos resultados em formato GeoPackage para posterior análise e visualização.

### 4.7 Hierarquização da Rede Viária

A hierarquização funcional da rede viária foi realizada com base na frequência de utilização dos segmentos nas rotas calculadas. Para cada segmento viário, foi contabilizado o número de rotas que o atravessam, gerando um indicador de "fluxo acumulado" que reflete sua importância relativa para a conectividade territorial.

Os segmentos foram então classificados em cinco níveis hierárquicos utilizando o método de quantis, garantindo distribuição equilibrada de segmentos em cada classe:

**Tabela 3:** Classes de hierarquização viária

| Classe | Denominação | Descrição | Critério |
|--------|-------------|-----------|----------|
| A | Muito Alta | Segmentos essenciais para conectividade regional | Quintil superior (80-100%) |
| B | Alta | Segmentos de alta importância | Segundo quintil (60-80%) |
| C | Média | Segmentos de importância intermediária | Terceiro quintil (40-60%) |
| D | Baixa | Segmentos de menor fluxo | Quarto quintil (20-40%) |
| E | Muito Baixa | Segmentos de acesso local | Quintil inferior (0-20%) |

Esta classificação permite identificar os trechos viários estratégicos para a manutenção da conectividade territorial, subsidiando a priorização de investimentos em manutenção e pavimentação. Segmentos de classe A e B, por concentrarem maior fluxo de deslocamentos, representam candidatos prioritários para intervenções de melhoria da infraestrutura.

### 4.8 Validação

A validação dos resultados foi conduzida por meio de amostragem estratificada e comparação com fontes oficiais. Foram selecionados aleatoriamente municípios de diferentes regiões do estado para verificação visual dos segmentos identificados, utilizando imagens de satélite de alta resolução como referência. A análise buscou avaliar a completude do mapeamento, verificando se as estradas visíveis nas imagens correspondiam aos segmentos presentes na base gerada, bem como a acurácia posicional e a consistência da classificação.

A comparação espacial com a malha rodoviária do DER-SP permitiu verificar a efetividade do procedimento de exclusão, confirmando que os segmentos identificados como estradas municipais não apresentavam sobreposição com as rodovias estaduais e federais catalogadas. Eventuais discrepâncias foram analisadas para identificar limitações da metodologia e possíveis refinamentos futuros.

A validação das rotas calculadas foi realizada por amostragem, comparando trajetos simulados com rotas conhecidas e verificando a plausibilidade dos tempos e distâncias estimados.

### 4.9 Análise Estatística

A análise estatística dos resultados contemplou estatísticas descritivas e análises espaciais. As estatísticas descritivas incluíram o cálculo da extensão total da malha identificada, o número de segmentos por tipo de via segundo a classificação *highway* do OSM, o comprimento médio dos segmentos, e métricas das rotas calculadas (distância total, tempo médio, distribuição por classe hierárquica). As análises espaciais abrangeram o cálculo da densidade de estradas municipais por unidade de área (km/km²), a distribuição espacial por tipo de via, a agregação dos resultados por município e a identificação de padrões de conectividade regional.

---

## 5. Resultados

### 5.1 Extensão da Malha Municipal

A aplicação da metodologia proposta resultou na identificação de uma expressiva rede de estradas municipais no Estado de São Paulo. O processamento dos dados OSM, combinado com a exclusão espacial baseada na malha rodoviária do DER-SP, permitiu delimitar o conjunto de vias que, por inferência, correspondem à responsabilidade municipal.

**Tabela 4:** Estatísticas gerais da malha de estradas municipais no Estado de São Paulo

| Métrica | Valor |
|---------|-------|
| Extensão total | 166.428 km |
| Número de segmentos | 125.944 |
| Número de municípios | 645 |
| Comprimento médio por segmento | 1.321 m |
| Extensão média por município | 258 km |

### 5.2 Distribuição por Tipo de Via

A classificação dos segmentos identificados segundo a taxonomia do OpenStreetMap revela predominância de vias de menor hierarquia, condizente com o perfil esperado de estradas municipais rurais.

**Tabela 5:** Distribuição dos segmentos por tipo de via (highway)

| Tipo de Via (highway) | Segmentos | Percentual |
|-----------------------|-----------|------------|
| unclassified | 75.782 | 60,2% |
| track | 43.090 | 34,2% |
| tertiary | 7.072 | 5,6% |
| **Total** | **125.944** | **100%** |

A categoria *unclassified* representa a maioria dos segmentos (60,2%), correspondendo a estradas de uso público sem classificação hierárquica definida — perfil típico de estradas municipais rurais. As vias do tipo *track* (34,2%) representam acessos a propriedades rurais e caminhos agrícolas, enquanto as vias *tertiary* (5,6%) correspondem a estradas de ligação entre localidades menores.

### 5.3 Caracterização por Tipo de Pavimento

A análise do atributo *surface* dos segmentos identificados revela o perfil predominantemente não pavimentado da malha municipal.

**Tabela 6:** Distribuição dos segmentos por tipo de pavimento

| Tipo de Pavimento | Segmentos | Percentual |
|-------------------|-----------|------------|
| Não informado | 74.799 | 59,4% |
| unpaved (não pavimentado) | 32.511 | 25,8% |
| dirt (terra) | 8.891 | 7,1% |
| ground (solo natural) | 5.159 | 4,1% |
| asphalt (asfalto) | 3.290 | 2,6% |
| paved (pavimentado) | 536 | 0,4% |
| gravel (cascalho) | 243 | 0,2% |
| Outros | 515 | 0,4% |

Considerando os segmentos com informação de pavimento disponível, observa-se que aproximadamente **97%** das estradas municipais identificadas são não pavimentadas (terra, cascalho ou solo natural), enquanto apenas **3%** possuem revestimento asfáltico ou pavimentação. Este resultado é consistente com a realidade da infraestrutura viária rural brasileira.

### 5.4 Completude dos Atributos

A qualidade dos metadados disponíveis no OSM para as estradas municipais identificadas apresenta variação significativa entre os diferentes atributos.

**Tabela 7:** Completude dos atributos principais

| Atributo | Com informação | Sem informação | Completude |
|----------|----------------|----------------|------------|
| highway (tipo de via) | 125.944 | 0 | 100% |
| name (nome) | 11.987 | 113.957 | 9,5% |
| surface (pavimento) | 51.145 | 74.799 | 40,6% |
| ref (código) | 4.075 | 121.869 | 3,2% |

A baixa completude do atributo *name* (9,5%) é esperada para estradas rurais, que frequentemente não possuem denominação oficial. O atributo *ref* apresenta completude ainda menor (3,2%), confirmando a ausência de codificação padronizada para vias municipais.

### 5.5 Resultados do Cálculo de Rotas

O cálculo de rotas sobre a rede viária integrada gerou um conjunto expressivo de trajetos simulados, permitindo análise detalhada dos padrões de deslocamento territorial.

**Tabela 8:** Estatísticas das rotas calculadas

| Métrica | Valor |
|---------|-------|
| Número de rotas calculadas | 37.564 |
| Distância total percorrida | 2.146.317 km |
| Distância média por rota | 57,14 km |
| Distância mínima | 0,50 km |
| Distância máxima | 478,07 km |
| Tempo médio por rota | 1,14 h (68,6 min) |
| Tempo mínimo | 0,01 h |
| Tempo máximo | 9,56 h |

Os resultados revelam ampla variação nos padrões de deslocamento, com rotas variando desde conexões locais de 500 metros até trajetos regionais de quase 480 km. A distância média de 57,14 km e o tempo médio de 68,6 minutos refletem o perfil de deslocamentos intermunicipais típicos da configuração territorial paulista.

**Tabela 9:** Distribuição das rotas por faixa de distância

| Faixa de Distância | Número de Rotas | Percentual |
|--------------------|-----------------|------------|
| 0 - 20 km | 8.245 | 21,9% |
| 20 - 50 km | 12.387 | 33,0% |
| 50 - 100 km | 11.892 | 31,7% |
| 100 - 200 km | 4.156 | 11,1% |
| > 200 km | 884 | 2,4% |
| **Total** | **37.564** | **100%** |

A distribuição por faixa de distância mostra que a maioria das rotas (54,9%) concentra-se entre 20 e 100 km, correspondendo a deslocamentos de escala regional típicos de atividades econômicas e deslocamentos pendulares.

### 5.6 Hierarquização da Rede Viária

A hierarquização dos segmentos viários por frequência de utilização nas rotas calculadas gerou uma classificação funcional em cinco níveis.

**Tabela 10:** Distribuição dos segmentos por classe hierárquica

| Classe | Importância | Número de Rotas | Percentual |
|--------|-------------|-----------------|------------|
| A | Muito Alta | 7.502 | 20,0% |
| B | Alta | 7.504 | 20,0% |
| C | Média | 7.502 | 20,0% |
| D | Baixa | 7.504 | 20,0% |
| E | Muito Baixa | 7.552 | 20,1% |
| **Total** | | **37.564** | **100%** |

A distribuição equilibrada entre as classes resulta da aplicação do método de quantis, garantindo que cada nível hierárquico contenha proporção similar de rotas. Os segmentos classificados nas classes A e B (40% do total) representam os trechos de maior importância estratégica para a conectividade territorial, constituindo candidatos prioritários para investimentos em manutenção e pavimentação.

---

## 6. Resultados e Discussão

### 6.1 Distribuição Espacial da Malha Municipal

Os resultados obtidos revelam uma malha de estradas municipais de extensão significativa no Estado de São Paulo, totalizando mais de 166 mil quilômetros distribuídos em 125.944 segmentos. Para efeito de comparação, a malha rodoviária estadual sob gestão do DER-SP possui aproximadamente 22 mil quilômetros, o que significa que a rede de estradas municipais identificada é cerca de **7,5 vezes maior** que a malha estadual.

A Figura 2 apresenta a distribuição espacial das estradas municipais identificadas no Estado de São Paulo. A rede viária municipal cobre todo o território estadual, com maior densidade nas regiões de intensa atividade agropecuária do interior.

![Figura 2 - Rede de estradas municipais identificadas no Estado de São Paulo](figuras/resultado_vicinais.png)

**Figura 2:** Distribuição espacial das estradas municipais identificadas no Estado de São Paulo. A malha totaliza 166.428 km distribuídos em 125.944 segmentos.

### 6.2 Integração com a Malha Rodoviária Estadual

A Figura 3 ilustra a integração entre a malha de estradas municipais identificada e a rede de rodovias estaduais e federais sob gestão do DER-SP. A visualização evidencia a complementaridade entre as duas redes, com as estradas municipais funcionando como artérias alimentadoras do sistema rodoviário principal.

![Figura 3 - Integração entre estradas municipais e malha rodoviária DER-SP](figuras/resultado_vicinais_rotas_malhader.png)

**Figura 3:** Integração entre a rede de estradas municipais (em destaque) e a malha rodoviária estadual e federal do DER-SP. A sobreposição demonstra a função alimentadora das vias municipais.

A predominância de vias não pavimentadas (97% dos segmentos com informação disponível) evidencia o desafio da infraestrutura viária rural paulista e aponta para demandas significativas de investimento em pavimentação e manutenção. A extensão média de 258 km de estradas municipais por município sugere responsabilidades expressivas para as administrações locais, muitas das quais dispõem de recursos limitados para gestão viária.

### 6.3 Análise das Rotas e Padrões de Conectividade

A Figura 4 apresenta as rotas calculadas sobre a rede viária integrada, demonstrando os padrões de conectividade territorial entre os municípios paulistas.

![Figura 4 - Rotas calculadas sobre a rede viária](figuras/resultado_vicinais_rotas.png)

**Figura 4:** Rotas calculadas utilizando a rede viária integrada (estradas municipais + malha DER-SP). Foram processadas 37.564 rotas totalizando 2.146.317 km de percursos simulados.

A análise das rotas revela padrões importantes de dependência territorial. A distância média de 57,14 km por rota indica que os deslocamentos intermunicipais típicos no interior paulista envolvem percursos de extensão moderada, com tempo médio de deslocamento de 68,6 minutos. Esta configuração reflete tanto a densidade da rede viária quanto a distribuição espacial das sedes municipais.

O tempo máximo de viagem de 9,56 horas identificado em algumas rotas indica a existência de conexões de longa distância que atravessam múltiplas regiões do estado. Estas rotas, embora minoritárias (apenas 2,4% das rotas excedem 200 km), revelam a importância de garantir conectividade em escala macrorregional.

### 6.4 Hierarquização e Priorização de Investimentos

A hierarquização funcional dos segmentos viários constitui ferramenta estratégica para orientar políticas de investimento em infraestrutura. Os segmentos classificados nas classes A (Muito Alta) e B (Alta), que concentram os maiores fluxos simulados, representam aproximadamente 40% da rede analisada e constituem candidatos prioritários para intervenções de melhoria.

A identificação destes trechos estratégicos permite aos gestores públicos:
- Priorizar recursos de manutenção em vias de maior impacto
- Direcionar investimentos de pavimentação para segmentos críticos
- Identificar gargalos que comprometem a conectividade regional
- Planejar melhorias incrementais com base em critérios objetivos

### 6.5 Detalhamento em Escala Local

As Figuras 5 e 6 apresentam visualizações em escala de detalhe, permitindo observar a resolução espacial e a qualidade do mapeamento em nível local.

![Figura 5 - Detalhe da rede viária em escala local](figuras/resultado_zoom2.png)

**Figura 5:** Visualização em escala de detalhe da rede de estradas municipais, evidenciando a granularidade do mapeamento OSM.

![Figura 6 - Detalhe da rede viária em área rural](figuras/resutlados_zoom3.png)

**Figura 6:** Detalhe da rede viária em região rural, mostrando a conectividade entre propriedades e a integração com vias de maior hierarquia.

As visualizações em escala local demonstram a capacidade da metodologia em capturar a capilaridade da rede viária municipal, incluindo acessos a propriedades rurais e caminhos agrícolas que tipicamente não constam em bases oficiais.

### 6.6 Matriz Origem-Destino e Aplicações Logísticas

A Figura 7 apresenta a matriz origem-destino calculada, demonstrando o potencial de aplicação para estudos de fluxos e planejamento logístico.

![Figura 7 - Matriz origem-destino](figuras/matrixod.png)

**Figura 7:** Matriz origem-destino calculada sobre a rede viária integrada. A matriz contempla 37.564 pares OD com distância total de 2.146.317 km percorridos.

A capacidade de calcular rotas e matrizes origem-destino sobre a rede integrada apresenta aplicações relevantes para:

- **Logística agrícola:** modelagem de rotas de escoamento da produção agropecuária desde propriedades rurais até unidades de beneficiamento e terminais de exportação.

- **Planejamento de transporte escolar:** otimização de itinerários de veículos que coletam estudantes em áreas rurais.

- **Serviços de saúde:** análise de acessibilidade a equipamentos de saúde e otimização de rotas de ambulâncias.

- **Distribuição de insumos:** planejamento de rotas de entrega de fertilizantes, defensivos e outros insumos agrícolas.

### 6.7 Limitações da Metodologia

A metodologia desenvolvida apresenta limitações relacionadas tanto aos dados de origem quanto às regras de inferência adotadas. No que se refere aos dados OSM, observa-se heterogeneidade de cobertura espacial, com áreas metropolitanas geralmente melhor mapeadas que regiões rurais remotas. A variabilidade na qualidade do mapeamento, decorrente dos diferentes níveis de experiência dos contribuidores voluntários, pode resultar em inconsistências na classificação de vias. Adicionalmente, o OSM não registra a esfera de governo responsável pela via, exigindo inferência por outros atributos.

Quanto às regras de inferência, há dificuldade em distinguir vias municipais de estaduais não numeradas, sendo possível que algumas rodovias estaduais não codificadas no OSM tenham sido erroneamente incluídas como municipais. O buffer de 50 metros utilizado para exclusão pode também eliminar estradas municipais legítimas que correm paralelas a rodovias estaduais. A ausência de delimitação precisa entre área urbana e rural pode ainda resultar em inclusão ou exclusão inadequada de vias periurbanas.

Em relação ao cálculo de rotas, as velocidades atribuídas aos diferentes tipos de via são estimativas baseadas em padrões típicos, podendo não refletir as condições reais de trafegabilidade em segmentos específicos. Fatores como condições climáticas, estado de conservação e restrições de tráfego não foram considerados no modelo.

### 6.8 Comparação com Outros Estudos

O resultado de 166.428 km de estradas municipais identificadas é consistente com estimativas nacionais que apontam a malha viária municipal como a mais extensa do país. Estudos do DNIT indicam que as estradas municipais representam mais de 80% da extensão total da malha viária brasileira, embora concentrem menos de 20% dos recursos de manutenção. A proporção encontrada entre malha municipal (166 mil km) e estadual (22 mil km) no Estado de São Paulo — razão de 7,5:1 — está alinhada com esses parâmetros nacionais.

### 6.9 Aplicabilidade dos Resultados

A base de estradas municipais gerada neste estudo, combinada com a análise de rotas e hierarquização, apresenta diversas aplicações potenciais para o planejamento territorial e a gestão de infraestrutura. No âmbito do planejamento de investimentos, permite a identificação de municípios com maior extensão de malha municipal e de trechos estratégicos que concentram maiores fluxos, viabilizando o dimensionamento de recursos e a priorização de intervenções baseada em critérios objetivos.

Para estudos de acessibilidade, a metodologia possibilita análises de conectividade rural e identificação de comunidades com déficit de acesso. Na esfera da logística agrícola, a base permite modelagem de rotas de escoamento da produção agropecuária e identificação de gargalos que impactam a competitividade do setor. Para gestão de emergências, viabiliza o planejamento de rotas alternativas e a identificação de acessos críticos. No contexto de políticas públicas, constitui subsídio relevante para programas estaduais de apoio à infraestrutura viária municipal.

---

## 7. Conclusão

Este trabalho desenvolveu e aplicou uma metodologia objetiva para identificação, mapeamento e análise de acessibilidade de estradas municipais no Estado de São Paulo utilizando dados colaborativos do OpenStreetMap. Os resultados demonstram a viabilidade técnica de construir uma base cartográfica unificada da malha viária municipal a partir de dados abertos, preenchendo uma lacuna informacional significativa para o planejamento territorial e a gestão de infraestrutura.

A identificação de **125.944 segmentos** totalizando **166.428 km** de estradas municipais revela a expressiva dimensão dessa rede viária, que supera em mais de sete vezes a extensão da malha rodoviária estadual. O perfil predominantemente não pavimentado das vias (97%) evidencia demandas significativas de investimento e a importância de políticas públicas voltadas à infraestrutura rural.

A análise de acessibilidade, através do cálculo de **37.564 rotas** totalizando **2.146.317 km** de percursos simulados, permitiu caracterizar os padrões de conectividade territorial e hierarquizar os segmentos viários por importância funcional. A distância média de **57,14 km** e o tempo médio de **68,6 minutos** por rota refletem a configuração territorial do estado e as condições típicas de deslocamento intermunicipal.

A hierarquização em cinco classes de importância (A a E) constitui ferramenta prática para orientar políticas de investimento, permitindo identificar os 40% de segmentos (classes A e B) que concentram os maiores fluxos e, portanto, representam prioridades para intervenções de manutenção e pavimentação.

### 7.1 Principais Contribuições

- Desenvolvimento de metodologia reproduzível para inferência de estradas municipais a partir de dados OSM
- Geração de base geoespacial unificada com 166.428 km de estradas municipais paulistas
- Caracterização da malha por tipo de via, pavimentação e completude de atributos
- Cálculo de matriz de rotas com 37.564 trajetos e 2.146.317 km percorridos
- Hierarquização funcional dos segmentos viários em cinco classes de importância
- Disponibilização de dataset em formato aberto (GeoPackage) para uso em pesquisas e políticas públicas

### 7.2 Trabalhos Futuros

- Refinamento das regras de classificação com validação de campo
- Análise de distribuição espacial por município e mesorregião
- Integração com dados de tráfego real e contagens volumétricas
- Análise temporal da evolução da malha municipal
- Modelagem de custos de manutenção por classe hierárquica
- Aplicação da metodologia em outros estados brasileiros
- Desenvolvimento de índice de priorização para pavimentação
- Integração com dados socioeconômicos para análise de impacto

---

## 8. Referências Bibliográficas

### OpenStreetMap

- Haklay, M., & Weber, P. (2008). OpenStreetMap: User-Generated Street Maps. *IEEE Pervasive Computing*, 7(4), 12-18.

- Neis, P., Zielstra, D., & Zipf, A. (2012). The Street Network Evolution of Crowdsourced Maps: OpenStreetMap in Germany 2007–2011. *Future Internet*, 4(1), 1-21.

- Barrington-Leigh, C., & Millard-Ball, A. (2017). The world's user-generated road map is more than 80% complete. *PLOS ONE*, 12(8), e0180698.

### Estradas Municipais e Infraestrutura Rural

- BRASIL. Lei nº 5.917, de 10 de setembro de 1973. Aprova o Plano Nacional de Viação e dá outras providências.

- DNIT. (2006). *Manual de Pavimentação*. Departamento Nacional de Infraestrutura de Transportes.

- CNT. (2023). *Pesquisa CNT de Rodovias*. Confederação Nacional do Transporte.

### Geoprocessamento e SIG

- Longley, P. A., Goodchild, M. F., Maguire, D. J., & Rhind, D. W. (2015). *Geographic Information Science and Systems* (4th ed.). Wiley.

- Burrough, P. A., McDonnell, R. A., & Lloyd, C. D. (2015). *Principles of Geographical Information Systems* (3rd ed.). Oxford University Press.

### Análise de Redes e Acessibilidade

- Rodrigue, J. P., Comtois, C., & Slack, B. (2020). *The Geography of Transport Systems* (5th ed.). Routledge.

- Dijkstra, E. W. (1959). A note on two problems in connexion with graphs. *Numerische Mathematik*, 1(1), 269-271.

- Handy, S. L., & Niemeier, D. A. (1997). Measuring accessibility: an exploration of issues and alternatives. *Environment and Planning A*, 29(7), 1175-1194.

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

### Apêndice D: Atributos das Rotas Calculadas

**Tabela A1:** Descrição dos atributos do arquivo de rotas (ROTAS_SP1.shp)

| Atributo | Descrição | Tipo |
|----------|-----------|------|
| origin | Identificador do ponto de origem | String |
| dest | Identificador do ponto de destino | String |
| travel_dis | Distância total da rota em km | Float |
| travel_tim | Tempo estimado de viagem em horas | Float |
| geometry | Geometria da rota (LineString) | Geometry |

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
- DER-SP: https://www.der.sp.gov.br
- Scripts e resultados: [repositório a ser definido]
