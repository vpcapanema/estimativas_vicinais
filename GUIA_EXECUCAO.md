# Guia de Execução do Projeto
# Estradas Vicinais Municipais - Estado de São Paulo

Este documento descreve o passo a passo para executar todo o pipeline do projeto.

## 📋 Pré-requisitos

### 1. Software Necessário
- **Python 3.12+** instalado e configurado
- **PostgreSQL 14+** com extensão **PostGIS 3+**
- **Git** (opcional, para controle de versão)

### 2. Configuração do Ambiente Virtual Python

```bash
# Navegar até o diretório do projeto
cd D:\ESTUDO_VICINAIS

# O ambiente virtual já está criado em .venv
# Ativar o ambiente virtual
.\.venv\Scripts\Activate.ps1

# Instalar dependências
pip install -r requirements.txt
```

### 3. Configuração do Banco de Dados PostgreSQL

```sql
-- Conectar ao PostgreSQL como superusuário
psql -U postgres

-- Criar banco de dados
CREATE DATABASE estradas_vicinais;

-- Conectar ao banco
\c estradas_vicinais

-- Habilitar PostGIS
CREATE EXTENSION postgis;
CREATE EXTENSION postgis_topology;

-- Verificar instalação
SELECT PostGIS_Version();
```

### 4. Configurar Variáveis de Ambiente

```bash
# Copiar arquivo de exemplo
cp .env.example .env

# Editar .env com suas credenciais
# DB_HOST=localhost
# DB_PORT=5432
# DB_NAME=estradas_vicinais
# DB_USER=postgres
# DB_PASSWORD=sua_senha_aqui
```

## 🚀 Execução do Pipeline

### Etapa 1: Download de Dados (30-60 minutos)

```bash
python scripts/01_download_dados.py
```

**O que faz:**
- Baixa dados OSM do Brasil (Geofabrik) - ~2GB
- Baixa limites municipais de SP (IBGE)
- Baixa setores censitários de SP (IBGE)
- Extrai arquivos ZIP automaticamente

**Resultado esperado:**
- `dados/osm/brazil-latest.osm.pbf`
- `dados/ibge/SP_Municipios_2022.zip` (extraído)
- `dados/ibge/sp_setores_censitarios.zip` (extraído)

### Etapa 2: Importar Dados para PostgreSQL (1-3 horas)

**2.1. Importar OSM com osm2pgsql**

Instalar osm2pgsql primeiro:
- Windows: https://github.com/openstreetmap/osm2pgsql/releases
- Ou via WSL/Linux: `sudo apt install osm2pgsql`

```bash
# Importar OSM para PostgreSQL
osm2pgsql -c -d estradas_vicinais -U postgres \
  --hstore-all \
  --style osm2pgsql.style \
  dados/osm/brazil-latest.osm.pbf
```

**2.2. Importar Limites Municipais e Áreas Urbanas**

```bash
python scripts/02_importar_postgresql.py
```

**O que faz:**
- Importa shapefiles de municípios para tabela `municipios_sp`
- Processa setores censitários urbanos
- Cria tabela `areas_urbanas_sp`
- Cria índices espaciais

### Etapa 3: Processar e Classificar Vicinais (30-60 minutos)

```bash
python scripts/03_processar_vicinais.py
```

**O que faz:**
- Aplica regras de classificação da metodologia
- Filtra rodovias OSM segundo critérios
- Separa área urbana/rural
- Associa trechos a municípios
- Calcula comprimentos e estatísticas
- Cria tabela `estradas_vicinais_municipais_sp`
- Gera estatísticas por município
- Exporta CSVs de resultados

**Resultado esperado:**
- Tabela com milhares de segmentos vicinais
- Arquivo `resultados/estatisticas/estatisticas_municipios.csv`
- Arquivo `resultados/estatisticas/top20_municipios.csv`

### Etapa 4: Validação (Opcional - Manual)

```bash
python scripts/04_validacao.py
```

**O que faz:**
- Seleciona amostra de municípios
- Gera relatório de validação
- Compara com fontes oficiais (se disponíveis)

### Etapa 5: Análise Estatística Avançada

```bash
python scripts/05_estatisticas.py
```

**O que faz:**
- Análises descritivas detalhadas
- Análises regionais (mesorregiões)
- Testes estatísticos
- Geração de tabelas para o artigo

### Etapa 6: Gerar Visualizações e Mapas (10-20 minutos)

```bash
python scripts/06_visualizacao.py
```

**O que faz:**
- Mapa do estado completo com vicinais
- Mapa coroplético de densidade
- Gráfico top 20 municípios
- Gráfico de distribuição por tipo de via
- Histograma de extensão por município

**Resultados:**
- Figuras em alta resolução (300 DPI) em `artigo/figuras/`

### Etapa 7: Compilar Artigo para PDF

```bash
# Opção 1: Usar Pandoc (recomendado)
pandoc artigo/artigo_estradas_vicinais.md \
  -o artigo/artigo_estradas_vicinais.pdf \
  --pdf-engine=xelatex \
  --toc \
  --number-sections \
  -V geometry:margin=2.5cm \
  -V fontsize=12pt

# Opção 2: Usar Markdown to PDF (VS Code Extension)
# Abrir artigo_estradas_vicinais.md
# Clicar com botão direito > Markdown PDF: Export (pdf)

# Opção 3: Script Python
python scripts/07_gerar_pdf.py
```

## 📊 Verificação dos Resultados

### Consultas SQL Úteis

```sql
-- Total de segmentos vicinais
SELECT COUNT(*) FROM estradas_vicinais_municipais_sp;

-- Extensão total em km
SELECT SUM(comprimento_m) / 1000 AS extensao_total_km 
FROM estradas_vicinais_municipais_sp;

-- Top 10 municípios
SELECT nome_municipio, extensao_total_km
FROM estatisticas_municipios
ORDER BY extensao_total_km DESC
LIMIT 10;

-- Distribuição por tipo de via
SELECT highway, COUNT(*), SUM(comprimento_m)/1000 as km_total
FROM estradas_vicinais_municipais_sp
GROUP BY highway
ORDER BY km_total DESC;
```

### Visualização no QGIS (Opcional)

1. Abrir QGIS
2. Adicionar camada PostGIS:
   - Database > New Connection
   - Configurar conexão com `estradas_vicinais`
3. Adicionar camadas:
   - `municipios_sp`
   - `estradas_vicinais_municipais_sp`
   - `areas_urbanas_sp`

## ⚠️ Solução de Problemas

### Erro de Memória no osm2pgsql
```bash
# Usar opção slim com cache maior
osm2pgsql -c -d estradas_vicinais \
  --slim \
  -C 4000 \
  --hstore-all \
  dados/osm/brazil-latest.osm.pbf
```

### Erro de Conexão PostgreSQL
- Verificar se PostgreSQL está rodando: `pg_ctl status`
- Verificar credenciais no arquivo `.env`
- Verificar se PostGIS está instalado: `SELECT PostGIS_Version();`

### Erro ao Importar Shapefiles
- Verificar encoding (deve ser UTF-8)
- Verificar sistema de coordenadas (EPSG:31983)

## 📝 Checklist de Conclusão

- [ ] Todos os dados baixados
- [ ] Dados importados para PostgreSQL
- [ ] Tabela de vicinais criada com sucesso
- [ ] Estatísticas calculadas
- [ ] Visualizações geradas
- [ ] Artigo completo e revisado
- [ ] PDF final gerado

## 🎯 Resultados Esperados

Ao final do pipeline, você terá:

1. **Banco de dados espacial** completo com:
   - Rede viária OSM filtrada
   - Limites municipais
   - Estradas vicinais classificadas
   - Estatísticas por município

2. **Arquivos de resultados**:
   - CSVs com estatísticas
   - Figuras em alta resolução
   - Mapas temáticos

3. **Artigo científico** em PDF com:
   - Introdução e revisão bibliográfica
   - Metodologia detalhada
   - Resultados com mapas e gráficos
   - Discussão e conclusões
   - Referências bibliográficas

## 📧 Suporte

Em caso de dúvidas ou problemas:
- Verificar documentação do projeto no README.md
- Consultar logs de erro dos scripts
- Revisar configurações no arquivo config.py

---

**Tempo total estimado:** 4-8 horas (dependendo do hardware e conexão)

**Última atualização:** 25 de novembro de 2025
