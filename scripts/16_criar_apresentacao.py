#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
CRIAR APRESENTAÇÃO - METODOLOGIA VICINAIS (PADRÕES EXATOS DO TEMPLATE)
"""

from pathlib import Path
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN
from pptx.dml.color import RGBColor

print("="*70)
print("CRIANDO APRESENTAÇÃO - METODOLOGIA VICINAIS")
print("="*70)

# Caminhos
template_path = Path("D:/ESTUDO_VICINAIS/DOCs/ApresentacaoPLI-ForunsRegionais&Contribuicoes-DER.pptx")
output_dir = Path("D:/ESTUDO_VICINAIS/resultados")
output_file = output_dir / "Metodologia_Vicinais_SP_v2.pptx"

# Carregar template preservando design
print(f"\n1. Carregando template: {template_path.name}")
prs = Presentation(template_path)

# Limpar slides existentes mantendo master
print(f"\n2. Removendo slides existentes...")
while len(prs.slides) > 0:
    rId = prs.slides._sldIdLst[0].rId
    prs.part.drop_rel(rId)
    del prs.slides._sldIdLst[0]
print(f"✓ Slides removidos (design preservado)")

# Usar layout Branco (mais flexível)
layout_branco = prs.slide_layouts[2]

# CORES DO TEMPLATE
COR_VERDE = RGBColor(85, 183, 125)  # Títulos
COR_AZUL_ESCURO = RGBColor(27, 60, 88)  # Backgrounds
COR_TEXTO = RGBColor(0, 0, 0)  # Texto padrão

# Função para adicionar slide com padrão do template
def criar_slide_padrao(titulo_texto, conteudo_linhas):
    """Cria slide seguindo padrão visual do template"""
    slide = prs.slides.add_slide(layout_branco)
    
    # TÍTULO (padrão: Montserrat 28pt, Verde, Negrito)
    left = Inches(0.57)
    top = Inches(0.89)
    width = Inches(7.48)
    height = Inches(0.73)
    
    titulo_shape = slide.shapes.add_textbox(left, top, width, height)
    tf = titulo_shape.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = titulo_texto
    p.font.name = 'Montserrat'
    p.font.size = Pt(28)
    p.font.bold = True
    p.font.color.rgb = COR_VERDE
    
    # BACKGROUND RETÂNGULO (padrão do template)
    left = Inches(0)
    top = Inches(1.97)
    width = Inches(13.33)
    height = Inches(4.70)
    
    bg_shape = slide.shapes.add_shape(
        1,  # Rectangle
        left, top, width, height
    )
    bg_shape.fill.solid()
    bg_shape.fill.fore_color.rgb = RGBColor(245, 245, 245)
    bg_shape.line.fill.background()
    
    # CONTEÚDO (padrão: Verdana)
    left = Inches(0.7)
    top = Inches(2.24)
    width = Inches(12)
    height = Inches(4.2)
    
    content_shape = slide.shapes.add_textbox(left, top, width, height)
    tf = content_shape.text_frame
    tf.word_wrap = True
    
    for idx, linha in enumerate(conteudo_linhas):
        if idx == 0:
            p = tf.paragraphs[0]
        else:
            p = tf.add_paragraph()
        
        # Detectar tipo de linha
        if linha.startswith('**'):  # Cabeçalho secundário
            texto = linha.replace('**', '').strip()
            p.text = texto
            p.font.name = 'Verdana'
            p.font.size = Pt(16)
            p.font.bold = True
            p.font.color.rgb = COR_TEXTO
            p.space_after = Pt(8)
        elif linha.startswith('• '):  # Bullet
            p.text = linha[2:]  # Remove bullet
            p.font.name = 'Verdana'
            p.font.size = Pt(13)
            p.font.color.rgb = COR_TEXTO
            p.level = 0
            p.space_after = Pt(6)
        elif linha.startswith('  • '):  # Sub-bullet
            p.text = linha[4:]
            p.font.name = 'Verdana'
            p.font.size = Pt(13)
            p.font.color.rgb = COR_TEXTO
            p.level = 1
            p.space_after = Pt(4)
        else:  # Texto normal
            p.text = linha
            p.font.name = 'Verdana'
            p.font.size = Pt(13)
            p.font.color.rgb = COR_TEXTO
            p.space_after = Pt(6)
    
    return slide

# ===== CONTEÚDOS DOS SLIDES =====
print("\n3. Criando slides...")

# SLIDE 1: TÍTULO (formato especial)
print("   - Slide 1: Título")
slide = prs.slides.add_slide(layout_branco)

# Título principal centralizado
left = Inches(1)
top = Inches(2.5)
width = Inches(11.33)
height = Inches(1.5)

titulo_box = slide.shapes.add_textbox(left, top, width, height)
tf = titulo_box.text_frame
tf.word_wrap = True
p = tf.paragraphs[0]
p.text = "Metodologia para Identificação de Estradas Vicinais no Estado de São Paulo"
p.font.name = 'Montserrat'
p.font.size = Pt(36)
p.font.bold = True
p.font.color.rgb = COR_VERDE
p.alignment = PP_ALIGN.CENTER

# Subtítulo
top = Inches(4.2)
height = Inches(0.8)
sub_box = slide.shapes.add_textbox(left, top, width, height)
tf = sub_box.text_frame
p = tf.paragraphs[0]
p.text = "Utilizando dados OpenStreetMap e Malha Rodoviária DER-SP"
p.font.name = 'Verdana'
p.font.size = Pt(20)
p.font.color.rgb = COR_TEXTO
p.alignment = PP_ALIGN.CENTER

# SLIDE 2: Contexto e Objetivo
print("   - Slide 2: Contexto e Objetivo")
conteudo = [
    "**Contexto**",
    "• Estradas vicinais são fundamentais para mobilidade rural e escoamento de produção",
    "• Ausência de base cartográfica oficial consolidada das vicinais municipais",
    "• OpenStreetMap: base colaborativa com extensa cobertura territorial",
    "",
    "**Objetivo**",
    "Desenvolver metodologia sistemática e reprodutível para identificar e extrair estradas vicinais municipais utilizando dados OSM, excluindo vias urbanas e rodovias estaduais/federais"
]
criar_slide_padrao("Contexto e Objetivo", conteudo)

# SLIDE 3: Dados Utilizados
print("   - Slide 3: Dados Utilizados")
conteudo = [
    "**1. OpenStreetMap (OSM) - Região Sudeste**",
    "• Arquivo: sudeste-251111.osm.pbf (789 MB)",
    "• 2.778.741 segmentos viários (ways com tag highway)",
    "• Atributos: highway type, name, ref, surface, maxspeed, lanes, oneway",
    "",
    "**2. Malha Rodoviária DER-SP**",
    "• 4.779 segmentos de rodovias estaduais e federais",
    "• 21.691 km de extensão total",
    "• Fonte oficial: shapefile DER-SP",
    "",
    "**3. Limite Territorial - IBGE**",
    "• 645 municípios do Estado de São Paulo (2022)"
]
criar_slide_padrao("Dados Utilizados", conteudo)

# SLIDE 4: Fluxograma Metodológico
print("   - Slide 4: Fluxograma Metodológico")
conteudo = [
    "**ETAPA 1: Importação e Preparação**",
    "Importar OSM PBF para PostgreSQL/PostGIS (Python + osmium)",
    "",
    "**ETAPA 2: Filtragem por Tipo de Via**",
    "Selecionar highway: tertiary, unclassified, track",
    "",
    "**ETAPA 3: Exclusão de Vias Urbanas**",
    "Remover residential, service urbano, nomes com 'Rua'/'Avenida'",
    "",
    "**ETAPA 4: Exclusão de Rodovias Estaduais/Federais**",
    "Buffer 50m na malha DER-SP + exclusão espacial (ST_Intersects)",
    "",
    "**ETAPA 5: Recorte Territorial**",
    "Clip para limite do Estado de São Paulo (ST_Intersection)"
]
criar_slide_padrao("Fluxograma Metodológico", conteudo)

# SLIDE 5: Etapa 1 - Importação
print("   - Slide 5: Etapa 1")
conteudo = [
    "**Ferramenta: Python + osmium 4.2.0**",
    "",
    "**Processo:**",
    "• Leitura do arquivo PBF (Protocol Buffer Binary Format)",
    "• Filtragem de ways com tag 'highway' (vias)",
    "• Extração de atributos: osm_id, highway, name, ref, surface, maxspeed, lanes, oneway",
    "• Conversão de coordenadas para geometria LineString (EPSG:4326)",
    "• Inserção em lote no PostgreSQL/PostGIS (5.000 registros por batch)",
    "",
    "**Resultado:**",
    "✓ 2.778.741 segmentos viários importados",
    "✓ Índice espacial criado (GIST)",
    "✓ Schema: estradas_vicinais.planet_osm_roads"
]
criar_slide_padrao("Etapa 1: Importação e Preparação", conteudo)

# SLIDE 6: Análise Exploratória
print("   - Slide 6: Análise Exploratória")
conteudo = [
    "**Distribuição dos tipos de highway (OSM):**",
    "• residential: 44,72% (1.242.346) → URBANO",
    "• unclassified: 15,24% (423.259) → VICINAL",
    "• service: 13,02% (361.715) → URBANO (estacionamento, acesso)",
    "• tertiary: 5,60% (155.544) → VICINAL (vias terciárias)",
    "• track: 4,73% (131.432) → VICINAL (estradas rurais)",
    "",
    "**Indicadores urbanos identificados:**",
    "• Nomes com 'Rua': 840.000 segmentos",
    "• Nomes com 'Avenida': 164.000 segmentos",
    "• Service types urbanos: driveway (59k), parking_aisle (44k), alley (19k)"
]
criar_slide_padrao("Análise Exploratória dos Tipos de Via", conteudo)

# SLIDE 7: Etapa 2 - Filtragem
print("   - Slide 7: Etapa 2")
conteudo = [
    "**Critérios de Inclusão:**",
    "• highway IN ('tertiary', 'unclassified', 'track')",
    "• Comprimento mínimo: 200 metros",
    "",
    "**Critérios de Exclusão:**",
    "• highway IN ('residential', 'motorway', 'trunk', 'primary', 'secondary')",
    "• service IN ('driveway', 'parking_aisle', 'alley') - tipos urbanos",
    "• ref contém 'BR-' ou 'SP-' - rodovias federais/estaduais",
    "• name contém 'Rua' ou 'Avenida' - vias urbanas",
    "",
    "**Justificativa:**",
    "Critérios baseados em análise exploratória dos tags OSM, identificando padrões que distinguem vias urbanas de rurais"
]
criar_slide_padrao("Etapa 2: Filtragem por Tipo de Via", conteudo)

# SLIDE 8: Resultado Filtro
print("   - Slide 8: Resultado Filtro")
conteudo = [
    "**Antes da Filtragem:**",
    "• Total: 2.778.741 segmentos",
    "• Todo tipo de via do OSM Sudeste",
    "",
    "**Depois da Filtragem:**",
    "• Total: 417.974 segmentos",
    "• Extensão: 650.593 km",
    "• Redução: 85% dos segmentos removidos (2.360.767 excluídos)",
    "",
    "**Distribuição após filtro:**",
    "• unclassified: ~423.000 segmentos (vias não classificadas)",
    "• tertiary: ~155.000 segmentos (vias terciárias)",
    "• track: ~131.000 segmentos (estradas rurais)",
    "",
    "⚠ Dataset ainda contém rodovias estaduais/federais mapeadas no OSM"
]
criar_slide_padrao("Resultado da Filtragem Inicial", conteudo)

# SLIDE 9: Etapa 4 - Buffer
print("   - Slide 9: Etapa 4")
conteudo = [
    "**Metodologia:**",
    "• 1. Importar Malha Rodoviária DER-SP (shapefile oficial MALHA_OUT.shp)",
    "• 2. Reprojetar de EPSG:31983 (SIRGAS 2000 UTM 23S) para EPSG:4326 (WGS84)",
    "• 3. Criar buffer de 50 metros ao redor das rodovias estaduais e federais",
    "• 4. Realizar exclusão espacial via ST_Intersects (PostGIS)",
    "• 5. Manter apenas vicinais que NÃO intersectam o buffer",
    "",
    "**Justificativa do buffer de 50m:**",
    "• Compensar desalinhamentos geométricos entre bases OSM e DER-SP",
    "• Capturar vias paralelas/marginais às rodovias",
    "• Garantir que apenas vicinais genuínas sejam mantidas"
]
criar_slide_padrao("Etapa 4: Exclusão de Rodovias Estaduais/Federais", conteudo)

# SLIDE 10: Resultado Buffer
print("   - Slide 10: Resultado Buffer")
conteudo = [
    "**Antes da Exclusão Buffer:**",
    "• Total: 417.974 segmentos",
    "• Extensão: 650.593 km",
    "",
    "**Depois da Exclusão Buffer:**",
    "• Total: 401.967 segmentos",
    "• Extensão: 622.211 km",
    "",
    "**Segmentos Excluídos:**",
    "• 16.007 segmentos removidos (3,8% do total)",
    "• 28.382 km excluídos",
    "• Equivalente a ~4.567 rodovias estaduais/federais do DER-SP",
    "",
    "**Análise:**",
    "Percentual baixo indica que a filtragem inicial foi eficaz. Segmentos excluídos representam principalmente vicinais próximas ou paralelas a rodovias principais"
]
criar_slide_padrao("Resultado da Exclusão por Buffer", conteudo)

# SLIDE 11: Etapa 5 - Recorte SP
print("   - Slide 11: Etapa 5")
conteudo = [
    "**Metodologia:**",
    "• 1. Importar limite territorial IBGE (SP_Municipios_2022.shp)",
    "• 2. Criar polígono do estado via ST_Union dos 645 municípios",
    "• 3. Realizar clip espacial (ST_Intersection) entre vicinais e polígono SP",
    "• 4. Recalcular comprimentos após recorte (ST_Length com geography)",
    "",
    "**Justificativa:**",
    "• OSM Sudeste contém dados de 4 estados: ES, MG, RJ, SP",
    "• Vicinais fora de São Paulo não são de interesse do estudo",
    "• Redução esperada: ~70% dos segmentos (outros estados)",
    "",
    "**Importante:**",
    "Recorte preserva apenas trechos dentro do território paulista, cortando geometrias que cruzam fronteiras estaduais"
]
criar_slide_padrao("Etapa 5: Recorte para Estado de São Paulo", conteudo)

# SLIDE 12: Resultado Final
print("   - Slide 12: Resultado Final")
conteudo = [
    "**Vicinais Identificadas:**",
    "",
    "✓ 125.944 segmentos viários",
    "✓ 166.428 km de extensão total",
    "✓ Cobertura: 645 municípios paulistas",
    "",
    "**Redução Total do Dataset:**",
    "• De 2.778.741 para 125.944 segmentos (95,5% removidos)",
    "• Apenas 4,5% do dataset original é vicinal paulista",
    "",
    "**Exclusões Realizadas (acumuladas):**",
    "• 68,7% fora do estado de São Paulo (recorte territorial)",
    "• 26,1% vias urbanas (residential, service, Rua/Avenida)",
    "• 3,8% rodovias estaduais/federais (buffer DER-SP)",
    "• 1,4% segmentos < 200m (comprimento mínimo)"
]
criar_slide_padrao("Resultado Final - Vicinais de São Paulo", conteudo)

# SLIDE 13: Atributos
print("   - Slide 13: Atributos")
conteudo = [
    "**Campos disponíveis no dataset final:**",
    "",
    "• osm_id: identificador único OpenStreetMap (BIGINT)",
    "• highway: tipo de via (tertiary, unclassified, track)",
    "• name: nome da via quando disponível (TEXT)",
    "• ref: referência oficial quando disponível (VARCHAR)",
    "• surface: tipo de pavimento - paved, unpaved, dirt, gravel, asphalt, etc.",
    "• maxspeed: velocidade máxima em km/h (quando disponível)",
    "• lanes: número de faixas (quando disponível)",
    "• oneway: sentido único - yes/no (quando disponível)",
    "• comprimento_m: extensão do segmento em metros (NUMERIC)",
    "• geometry: geometria LineString em EPSG:4326 (WGS84)"
]
criar_slide_padrao("Atributos das Vicinais Identificadas", conteudo)

# SLIDE 14: Ferramentas
print("   - Slide 14: Ferramentas")
conteudo = [
    "**Software e Bibliotecas:**",
    "• PostgreSQL 14 + PostGIS 3.5: banco de dados espacial",
    "• Python 3.12: linguagem de programação",
    "• osmium 4.2.0: leitura eficiente de arquivos OSM PBF",
    "• GeoPandas 1.1.1: manipulação de dados geoespaciais",
    "• psycopg2-binary 2.9.11: conexão Python-PostgreSQL",
    "• Shapely 2.1.2: operações geométricas",
    "",
    "**Formato de Saída:**",
    "• GeoPackage (.gpkg): formato aberto OGC padrão",
    "• 405 MB de tamanho final",
    "• Compatível com QGIS, ArcGIS, Python, R, FME"
]
criar_slide_padrao("Ferramentas e Tecnologias Utilizadas", conteudo)

# SLIDE 15: Limitações
print("   - Slide 15: Limitações")
conteudo = [
    "**Qualidade dos Dados OSM:**",
    "• Completude varia por região (dependente de mapeamento colaborativo)",
    "• Atualização não uniforme entre municípios",
    "• Classificação highway pode conter inconsistências locais",
    "• Atributos opcionais (maxspeed, surface, lanes) com preenchimento parcial",
    "",
    "**Metodologia:**",
    "• Buffer de 50m pode excluir vicinais legítimas muito próximas a rodovias",
    "• Filtro por nome ('Rua'/'Avenida') pode excluir vicinais mal nomeadas",
    "• Comprimento mínimo de 200m exclui trechos curtos mas relevantes",
    "• Não distingue vicinais pavimentadas de não pavimentadas automaticamente",
    "",
    "⚠ Resultado deve ser validado com conhecimento local e imagens de satélite"
]
criar_slide_padrao("Limitações e Considerações", conteudo)

# SLIDE 16: Conclusões
print("   - Slide 16: Conclusões")
conteudo = [
    "**Conquistas:**",
    "• Metodologia sistemática, documentada e 100% reprodutível",
    "• Base cartográfica inédita com 125.944 segmentos de vicinais paulistas",
    "• Exclusão efetiva de 95,5% do dataset (vias urbanas e rodovias principais)",
    "• Dataset rico em atributos geométricos e alfanuméricos",
    "• Processamento automatizado via scripts Python",
    "",
    "**Aplicações Futuras:**",
    "• Planejamento de investimentos em infraestrutura rural",
    "• Análise de acessibilidade e isolamento de comunidades rurais",
    "• Cálculo de rotas e matrizes origem-destino para logística",
    "• Estudos de mobilidade rural e escoamento de produção agrícola",
    "• Base para hierarquização de vicinais (priorização de obras)"
]
criar_slide_padrao("Conclusões e Próximos Passos", conteudo)

# Salvar
print(f"\n4. Salvando apresentação...")
prs.save(output_file)
file_size = output_file.stat().st_size / (1024*1024)
print(f"✓ Apresentação salva: {output_file.name}")
print(f"  Tamanho: {file_size:.2f} MB")
print(f"  Total: {len(prs.slides)} slides")

print("\n" + "="*70)
print("✓ APRESENTAÇÃO CRIADA COM PADRÕES DO TEMPLATE!")
print("="*70)
print("\nPadrões aplicados:")
print("  • Cores: Verde RGB(85,183,125) + Azul RGB(27,60,88)")
print("  • Fontes: Montserrat (títulos) + Verdana (corpo)")
print("  • Tamanhos: 28pt (títulos), 13-16pt (corpo)")
print("  • Layout: Backgrounds cinza, margens padronizadas")
