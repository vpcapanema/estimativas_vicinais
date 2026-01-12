# 🎯 Integração DER-SP no Projeto

## ✅ Status: IMPLEMENTADO

A malha rodoviária oficial do **DER-SP** foi integrada ao projeto para **melhorar a precisão** na identificação de estradas vicinais municipais.

---

## 📍 O que é o DER-SP?

**DER-SP** = Departamento de Estradas de Rodagem de São Paulo

- Órgão responsável pela gestão do sistema rodoviário estadual
- Mantém dados oficiais de todas as rodovias SP-*
- Dados têm **autoridade oficial** para classificação de rodovias

---

## 🎯 Por que usar DER-SP?

### Problema Original:
- OSM pode classificar rodovias estaduais de forma inconsistente
- Tags OSM nem sempre refletem jurisdição real
- Risco de **falsos positivos**: identificar rodovia estadual como vicinal

### Solução com DER-SP:
✅ **Validação oficial** das rodovias estaduais  
✅ **Exclusão precisa** usando geometria oficial  
✅ **Redução de erros** na classificação  
✅ **Métricas de qualidade** (comparação OSM vs oficial)

---

## 📂 Localização dos Dados

```
dados/
└── der/
    ├── README.md                    # Documentação
    └── MALHA_RODOVIARIA/           # ← Cole os dados aqui
        ├── *.shp                    # Shapefile principal
        ├── *.shx, *.dbf, *.prj     # Arquivos auxiliares
        └── ...
```

### Como obter os dados:
1. **Portal DER-SP**: http://www.der.sp.gov.br
2. **GeoPortal SP**: https://datageo.ambiente.sp.gov.br/
3. **LAI**: Solicitar via Lei de Acesso à Informação

---

## 🛠️ Scripts Criados

### 1️⃣ `02b_importar_malha_der.py`
**Função**: Importa malha DER-SP para PostgreSQL

```powershell
python scripts/02b_importar_malha_der.py
```

**O que faz:**
- Busca automaticamente shapefile em `dados/der/MALHA_RODOVIARIA/`
- Analisa estrutura e mostra amostra dos dados
- Identifica rodovias estaduais (SP-*)
- Importa para tabela `malha_rodoviaria_der_sp`
- Cria índices espaciais
- Gera relatório com estatísticas

**Saída:**
- Tabela: `malha_rodoviaria_der_sp`
- Estatísticas: total de rodovias, extensão em km
- Identificação de SPs: coluna `eh_sp = true`

---

### 2️⃣ `03b_processar_vicinais_com_der.py`
**Função**: Processa vicinais usando DER-SP como referência

```powershell
python scripts/03b_processar_vicinais_com_der.py
```

**O que faz:**
1. **Cria buffer** de 50m ao redor de rodovias estaduais DER-SP
2. **Filtra OSM** excluindo segmentos dentro do buffer
3. **Identifica vicinais** com maior precisão
4. **Compara versões**: com DER-SP vs sem DER-SP
5. **Exporta resultados** validados

**Saídas:**
- Tabela: `estradas_vicinais_municipais_sp_v2`
- Tabela: `estatisticas_municipios_v2`
- CSV: `vicinais_municipais_sp_v2.csv`
- CSV: `estatisticas_municipios_v2.csv`
- Shapefile: `vicinais_municipais_sp_v2.shp`

---

## 🔄 Fluxo Atualizado

### ANTES (sem DER-SP):
```
OSM → Filtrar tags → Excluir urbano → Vicinais
```

### DEPOIS (com DER-SP):
```
OSM → Filtrar tags → Excluir DER-SP (buffer 50m) → Excluir urbano → Vicinais ✓
```

---

## 📊 Melhorias Esperadas

### Precisão:
- ✅ Redução de falsos positivos (rodovias estaduais classificadas como vicinais)
- ✅ Identificação mais conservadora e confiável
- ✅ Validação com dados oficiais

### Métricas de Qualidade:
- 📈 **Cobertura OSM**: % de rodovias DER-SP mapeadas no OSM
- 📉 **Segmentos excluídos**: Quantas vias OSM eram na verdade SPs
- 🎯 **Completude**: Comparação extensão OSM vs DER-SP

### Exemplo de Saída:
```
OpenStreetMap (rodovias SP-*):
  Segmentos:     2,847
  Extensão:  22,156.43 km

DER-SP (Oficial):
  Segmentos:     1,234
  Extensão:  23,405.12 km

Cobertura OSM: 94.7% ✓ Excelente cobertura!

Diferença (excluídos pelo filtro DER-SP):
  Segmentos:       342 (2.8%)
  Extensão:    1,248.69 km
```

---

## 🎮 Como Usar

### Opção A: Processamento Básico (sem DER-SP)
```powershell
python scripts/03_processar_vicinais.py
```
- Usa apenas dados OSM + IBGE
- Mais rápido
- Pode ter mais falsos positivos

### Opção B: Processamento Validado (com DER-SP) ⭐ RECOMENDADO
```powershell
# 1. Importar malha DER-SP
python scripts/02b_importar_malha_der.py

# 2. Processar com validação
python scripts/03b_processar_vicinais_com_der.py
```
- Usa OSM + IBGE + DER-SP
- Mais preciso e confiável
- Gera métricas de qualidade

---

## 📈 Tabelas Criadas

### `malha_rodoviaria_der_sp`
Malha completa do DER-SP importada

**Colunas principais:**
- `gid`: ID único
- `geometry`: Geometria da rodovia
- `comprimento_m`: Extensão em metros
- `eh_sp`: Flag indicando se é rodovia estadual (SP-*)
- Outros atributos do shapefile original

### `buffer_exclusao_der_sp`
Buffer de 50m ao redor de rodovias estaduais

**Uso:** Excluir segmentos OSM que estão próximos a SPs

### `estradas_vicinais_municipais_sp_v2`
Vicinais identificadas com validação DER-SP

**Diferenças da v1:**
- ✅ Excluídas vias próximas a rodovias DER-SP
- ✅ Menor risco de falsos positivos
- ✅ Coluna `validado_der = true`

---

## 📝 Documentação dos Dados

Consulte: [`dados/der/README.md`](../dados/der/README.md)

Contém:
- Descrição dos dados esperados
- Como obter os dados oficiais
- Estrutura do shapefile
- Troubleshooting

---

## 🔍 Análise Comparativa

O script gera automaticamente comparação entre:

### Versão 1 (sem DER-SP):
- Mais vicinais identificadas
- Pode incluir rodovias estaduais mal classificadas no OSM

### Versão 2 (com DER-SP):
- Menos vicinais (mais conservador)
- Maior confiabilidade
- Excluiu X segmentos que eram rodovias estaduais

---

## ✅ Vantagens da Integração

1. **Validação Oficial**: Dados oficiais do governo estadual
2. **Redução de Erros**: Menos falsos positivos
3. **Métricas de Qualidade**: Comparação OSM vs oficial
4. **Metodologia Robusta**: Aceita por revisores científicos
5. **Reproduzível**: Outros estados podem replicar

---

## ⚠️ Observações

### DER-SP é opcional?
- ✅ **Sim**: O projeto funciona sem DER-SP (script `03_processar_vicinais.py`)
- ⭐ **Recomendado**: Com DER-SP resulta em melhor qualidade

### E se não conseguir os dados?
- Use script básico (`03_processar_vicinais.py`)
- Mencione no artigo: "dados oficiais DER-SP não disponíveis"
- Sugira como trabalho futuro

### Posso usar para outros estados?
- **Sim!** Cada estado tem seu órgão equivalente:
  - DER-RJ, DER-MG, DAER-RS, etc.
  - Adapte os scripts para outros estados

---

## 📚 Referências

- **DER-SP**: http://www.der.sp.gov.br
- **Portal Dados Abertos SP**: https://www.dados.sp.gov.br/
- **GeoPortal SP**: https://datageo.ambiente.sp.gov.br/

---

## 🎓 Uso no Artigo Científico

### Seção Metodologia:
Adicione:
> "Para validação e exclusão precisa de rodovias estaduais, utilizou-se a malha rodoviária oficial do DER-SP (Departamento de Estradas de Rodagem de São Paulo). Foi criado um buffer de 50 metros ao redor das rodovias estaduais identificadas no banco de dados oficial, excluindo segmentos OSM que intersectassem essa zona."

### Seção Resultados:
Reporte:
- Cobertura OSM das rodovias estaduais (%)
- Número de segmentos excluídos pelo filtro DER-SP
- Comparação extensão OSM vs DER-SP

### Seção Discussão:
Argumente:
- Validação com dados oficiais aumenta confiabilidade
- OSM apresenta boa cobertura de rodovias estaduais (se > 90%)
- Metodologia pode ser replicada em outros estados

---

## 🚀 Próximos Passos

1. ✅ Obter dados DER-SP
2. ✅ Executar `02b_importar_malha_der.py`
3. ✅ Executar `03b_processar_vicinais_com_der.py`
4. ✅ Analisar resultados comparativos
5. ✅ Incorporar métricas no artigo
6. ✅ Atualizar visualizações (incluir camada DER-SP)

---

**Criado em:** 25/11/2025  
**Status:** ✅ Implementado e documentado  
**Testado:** ⏳ Aguardando dados DER-SP
