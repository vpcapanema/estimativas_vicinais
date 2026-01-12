# 🚀 Guia Rápido de Execução - Etapa 1
## Identificação de Estradas Vicinais Municipais

Este é um guia simplificado para executar a Etapa 1 do projeto.

---

## ⚡ Início Rápido (5 comandos)

```powershell
# 1. Ativar ambiente virtual
.\.venv\Scripts\Activate.ps1

# 2. Instalar dependências
python instalar_dependencias.py

# 3. Configurar banco (copiar e editar)
cp .env.example .env
# Editar .env com suas credenciais

# 4. Download de dados (30-60 min)
python scripts/01_download_dados.py

# 5. Ver resultados
python scripts/config.py
```

---

## 📋 Pré-requisitos

### 1. PostgreSQL + PostGIS

**Windows:**
```powershell
# Baixar PostgreSQL:
# https://www.postgresql.org/download/windows/

# Instalar PostGIS:
# Durante instalação do PostgreSQL, marcar "PostGIS"
# Ou via Stack Builder
```

**Configurar banco:**
```sql
-- No pgAdmin ou psql
CREATE DATABASE estradas_vicinais;
\c estradas_vicinais
CREATE EXTENSION postgis;
CREATE EXTENSION postgis_topology;

-- Verificar
SELECT PostGIS_Version();
```

### 2. osm2pgsql (para importar OSM)

**Windows:**
- Baixar: https://github.com/openstreetmap/osm2pgsql/releases
- Extrair e adicionar ao PATH
- Ou usar via WSL

**Verificar instalação:**
```powershell
osm2pgsql --version
```

---

## 🔧 Configuração

### 1. Editar .env

```bash
# Copiar template
cp .env.example .env

# Editar com suas credenciais
DB_HOST=localhost
DB_PORT=5432
DB_NAME=estradas_vicinais
DB_USER=postgres
DB_PASSWORD=sua_senha_aqui
```

### 2. Testar conexão

```powershell
python scripts/config.py
```

---

## 📥 Passo 1: Download de Dados

```powershell
python scripts/01_download_dados.py
```

**O que baixa:**
- ✓ OSM Brasil (Geofabrik) - ~2GB - 20-30 min
- ✓ Municípios SP (IBGE) - ~10MB - 1 min
- ✓ Setores Censitários SP - ~50MB - 5 min

**Resultado:**
```
dados/
├── osm/
│   └── brazil-latest.osm.pbf
└── ibge/
    ├── SP_Municipios_2022.zip (extraído)
    └── sp_setores_censitarios.zip (extraído)
```

---

## 📦 Passo 2: Importar OSM para PostgreSQL

### Método 1: osm2pgsql (Recomendado)

```powershell
# Navegar para pasta do projeto
cd D:\ESTUDO_VICINAIS

# Importar (1-3 horas)
osm2pgsql -c -d estradas_vicinais -U postgres `
  --host localhost `
  --hstore-all `
  --latlong `
  dados/osm/brazil-latest.osm.pbf
```

**Opções:**
- `-c`: Criar tabelas novas
- `-d`: Nome do banco
- `-U`: Usuário
- `--hstore-all`: Preservar todas as tags OSM
- `--latlong`: Usar coordenadas geográficas

**Resultado esperado:**
```
Tabelas criadas:
✓ planet_osm_point
✓ planet_osm_line
✓ planet_osm_roads  ← Usaremos esta
✓ planet_osm_polygon
```

### Método 2: Via Python (se osm2pgsql não disponível)

```powershell
# Instalar pyosmium
pip install osmium

# Converter PBF para GeoJSON (mais lento)
python scripts/converter_osm.py
```

---

## 📍 Passo 3: Importar Dados IBGE

```powershell
python scripts/02_importar_postgresql.py
```

**O que faz:**
1. Importa limites municipais → tabela `municipios_sp`
2. Processa setores censitários urbanos → tabela `areas_urbanas_sp`
3. Cria índices espaciais
4. Verifica se OSM foi importado

**Verificar resultado:**
```sql
-- No PostgreSQL
SELECT COUNT(*) FROM municipios_sp;      -- Deve retornar 645
SELECT COUNT(*) FROM areas_urbanas_sp;   -- Centenas de polígonos
SELECT COUNT(*) FROM planet_osm_roads;   -- Milhões de vias
```

---

## 🔄 Passo 4: Processar e Classificar Vicinais

```powershell
python scripts/03_processar_vicinais.py
```

**O que faz:**
1. Aplica regras de classificação
2. Filtra vias por tipo (highway)
3. Remove rodovias BR/SP
4. Separa urbano/rural
5. Associa a municípios
6. Calcula estatísticas

**Tempo:** 30-60 minutos

**Resultado:**
- Nova tabela: `estradas_vicinais_municipais_sp`
- CSV: `resultados/estatisticas/estatisticas_municipios.csv`
- CSV: `resultados/estatisticas/top20_municipios.csv`

---

## 📊 Passo 5: Gerar Visualizações

```powershell
python scripts/06_visualizacao.py
```

**Gera:**
- ✓ Mapa do estado com vicinais
- ✓ Mapa coroplético de densidade
- ✓ Gráfico top 20 municípios
- ✓ Distribuição por tipo de via
- ✓ Histogramas estatísticos

**Local:** `artigo/figuras/`

---

## ✅ Verificação de Resultados

### No PostgreSQL:

```sql
-- Estatísticas gerais
SELECT 
    COUNT(*) as total_segmentos,
    SUM(comprimento_m)/1000 as extensao_total_km,
    COUNT(DISTINCT cod_municipio) as num_municipios
FROM estradas_vicinais_municipais_sp;

-- Top 10 municípios
SELECT 
    nome_municipio,
    extensao_total_km,
    num_segmentos
FROM estatisticas_municipios
ORDER BY extensao_total_km DESC
LIMIT 10;

-- Distribuição por tipo de via
SELECT 
    highway,
    COUNT(*) as num_segmentos,
    ROUND(SUM(comprimento_m)/1000, 2) as km_total
FROM estradas_vicinais_municipais_sp
GROUP BY highway
ORDER BY km_total DESC;
```

### Via Python:

```python
import pandas as pd

# Ler estatísticas
df = pd.read_csv('resultados/estatisticas/estatisticas_municipios.csv')

print(f"Total de municípios: {len(df)}")
print(f"Extensão total: {df['extensao_total_km'].sum():,.2f} km")
print(f"\nTop 5:")
print(df[['nome_municipio', 'extensao_total_km']].head())
```

---

## 🐛 Solução de Problemas

### Erro: "osm2pgsql não encontrado"
```powershell
# Opção 1: Adicionar ao PATH
# Opção 2: Usar caminho completo
C:\Program Files\osm2pgsql\osm2pgsql.exe ...

# Opção 3: Usar WSL (Windows Subsystem for Linux)
wsl
sudo apt install osm2pgsql
osm2pgsql ...
```

### Erro: "Não foi possível conectar ao PostgreSQL"
```powershell
# Verificar se PostgreSQL está rodando
Get-Service -Name postgresql*

# Iniciar se necessário
Start-Service postgresql-x64-14

# Testar conexão
psql -U postgres -d estradas_vicinais
```

### Erro: "PostGIS não encontrado"
```sql
-- No PostgreSQL
CREATE EXTENSION IF NOT EXISTS postgis;
SELECT PostGIS_Version();
```

### Erro: "Memória insuficiente" no osm2pgsql
```powershell
# Usar modo "slim" com menos cache
osm2pgsql -c -d estradas_vicinais `
  --slim `
  -C 2000 `
  --hstore-all `
  dados/osm/brazil-latest.osm.pbf
```

### Erro: Importação Python falha
```powershell
# Reinstalar geopandas
pip uninstall geopandas fiona shapely
pip install geopandas

# Ou usar conda
conda install geopandas
```

---

## 📈 Resultados Esperados

Após execução completa:

| Métrica | Valor Esperado |
|---------|----------------|
| Segmentos vicinais | ~5.000 - 15.000 |
| Extensão total | ~30.000 - 80.000 km |
| Municípios cobertos | ~600-645 |
| Tempo total | 4-8 horas |

---

## 🎯 Checklist de Conclusão

- [ ] PostgreSQL + PostGIS instalado e funcionando
- [ ] Arquivo .env configurado
- [ ] Dados baixados (OSM + IBGE)
- [ ] OSM importado via osm2pgsql
- [ ] Municípios e áreas urbanas importados
- [ ] Vicinais processadas e classificadas
- [ ] Estatísticas geradas (CSVs)
- [ ] Visualizações criadas (PNGs)
- [ ] Resultados validados no PostgreSQL

---

## 📞 Próximos Passos

Após concluir a Etapa 1:

1. **Validar resultados**:
   - Comparar com fontes oficiais
   - Visualizar no QGIS
   - Análise amostral

2. **Preencher artigo**:
   - Adicionar dados reais na seção Resultados
   - Desenvolver Discussão
   - Completar Bibliografia

3. **Etapa 2** (opcional):
   - Hierarquização com análise de rotas OD
   - Usar plugin QGIS existente

---

**Documentação completa:** `README.md` e `GUIA_EXECUCAO.md`  
**Suporte:** Verificar logs de erro dos scripts  
**Data:** 25 de novembro de 2025
