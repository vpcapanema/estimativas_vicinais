#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Gera apresentação do projeto (estrutura solicitada):
- Introdução
- Problema
- Objetivos
- Metodologia (Base de Dados; Procedimentos Metodológicos)
- Resultados
- Discussões e Limitações
- Conclusão (com passos futuros)

Saída: resultados/Apresentacao_Vicinais_SP.pptx
"""

from pathlib import Path
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE

BASE = Path(r"D:\ESTUDO_VICINAIS")
SAIDA = BASE / "resultados" / "Apresentacao_Vicinais_SP.pptx"

def add_title_slide(prs: Presentation, title: str, subtitle: str | None = None):
    slide = prs.slides.add_slide(prs.slide_layouts[0])  # Title Slide
    slide.shapes.title.text = title
    if subtitle:
        slide.placeholders[1].text = subtitle

HEADER_COLOR_DEFAULT = RGBColor(85, 183, 125)  # verde do padrão visual (aprox.)
HEADER_COLOR_BLUE = RGBColor(0, 32, 96)       # azul escuro do padrão
TEXT_COLOR = RGBColor(255, 255, 255)

def add_section_slide(prs: Presentation, title: str, bullets: list[str], header_color: RGBColor | None = None):
    # Tenta usar layout em branco para controle total
    try:
        blank_idx = 6  # usualmente 'Blank'
        layout = prs.slide_layouts[blank_idx]
    except Exception:
        layout = prs.slide_layouts[5]  # fallback 'Title Only'
    slide = prs.slides.add_slide(layout)

    # Header rectangle (full width)
    left = Inches(0)
    top = Inches(0.4)
    width = prs.slide_width
    height = Inches(0.9)
    header_shape = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, left, top, width, height)
    header_shape.fill.solid()
    header_shape.fill.fore_color.rgb = header_color or HEADER_COLOR_DEFAULT
    header_shape.line.fill.background()

    # Header text on top of the rectangle
    margin = Inches(0.3)
    tb = slide.shapes.add_textbox(left + margin, top + Inches(0.1), width - 2 * margin, height - Inches(0.2))
    tf = tb.text_frame
    tf.clear()
    p = tf.paragraphs[0]
    run = p.add_run()
    run.text = title
    run.font.size = Pt(28)
    run.font.bold = True
    run.font.color.rgb = TEXT_COLOR
    try:
        run.font.name = "Montserrat"
    except Exception:
        pass

    # Content textbox for bullets
    c_left = Inches(0.8)
    c_top = top + height + Inches(0.3)
    c_width = prs.slide_width - Inches(1.6)
    c_height = prs.slide_height - c_top - Inches(0.6)
    content = slide.shapes.add_textbox(c_left, c_top, c_width, c_height)
    ctf = content.text_frame
    ctf.word_wrap = True
    ctf.clear()
    for i, b in enumerate(bullets):
        para = ctf.paragraphs[0] if i == 0 else ctf.add_paragraph()
        para.text = b
        para.level = 0
        para.font.size = Pt(18)
        try:
            para.font.name = "Montserrat"
        except Exception:
            pass

def add_cover_with_header(prs: Presentation, title: str, subtitle: str | None = None, header_color: RGBColor | None = None):
    slide = prs.slides.add_slide(prs.slide_layouts[6] if len(prs.slide_layouts) > 6 else prs.slide_layouts[0])
    # Header rectangle
    left = Inches(0)
    top = Inches(0.6)
    width = prs.slide_width
    height = Inches(1.2)
    header_shape = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, left, top, width, height)
    header_shape.fill.solid()
    header_shape.fill.fore_color.rgb = header_color or HEADER_COLOR_DEFAULT
    header_shape.line.fill.background()

    # Title
    margin = Inches(0.6)
    tb = slide.shapes.add_textbox(left + margin, top + Inches(0.2), width - 2 * margin, height - Inches(0.4))
    tf = tb.text_frame
    tf.clear()
    p = tf.paragraphs[0]
    run = p.add_run()
    run.text = title
    run.font.size = Pt(34)
    run.font.bold = True
    run.font.color.rgb = TEXT_COLOR
    try:
        run.font.name = "Montserrat"
    except Exception:
        pass

    # Subtitle
    if subtitle:
        sub_tb = slide.shapes.add_textbox(left + margin, top + height + Inches(0.3), width - 2 * margin, Inches(1.0))
        sub_tf = sub_tb.text_frame
        sub_tf.clear()
        sp = sub_tf.paragraphs[0]
        srun = sp.add_run()
        srun.text = subtitle
        srun.font.size = Pt(20)
        srun.font.color.rgb = RGBColor(50, 50, 50)
        try:
            srun.font.name = "Montserrat"
        except Exception:
            pass

def main():
    prs = Presentation()

    # Capa com cabeçalho
    add_cover_with_header(
        prs,
        title="Identificação e Hierarquização de Estradas Municipais — SP",
        subtitle="Metodologia, resultados e próximos passos"
    )

    # Introdução
    add_section_slide(
        prs,
        title="Introdução",
        bullets=[
            "Estradas vicinais são vitais para a logística rural e acesso a serviços",
            "Foco: identificar e priorizar estradas municipais em SP a partir de múltiplas fontes",
            "Integração de dados abertos (OSM, IBGE) e rede DER-SP para contexto",
        ],
        header_color=HEADER_COLOR_BLUE,
    )

    # Problema
    add_section_slide(
        prs,
        title="Problema",
        bullets=[
            "Inexistência de uma base unificada de estradas municipais para todo o estado",
            "Bases fragmentadas, diferentes padrões e lacunas de cobertura",
            "Dificuldade para planejamento, priorização e avaliação de investimentos",
        ],
        header_color=HEADER_COLOR_BLUE,
    )

    # Objetivos
    add_section_slide(
        prs,
        title="Objetivos",
        bullets=[
            "Propor metodologia para estimar/identificar estradas municipais (vicinais)",
            "Criar rotas prováveis a partir de matrizes OD",
            "Hierarquizar rotas por medidas de importância (ex.: comprimento/tempo)",
            "Entregar camadas geoespaciais e relatório de apoio à decisão",
        ],
        header_color=HEADER_COLOR_BLUE,
    )

    # Metodologia – Base de Dados
    add_section_slide(
        prs,
        title="Metodologia — Base de Dados",
        bullets=[
            "OpenStreetMap (OSM Sudeste): malha viária aberta (EPSG:4326)",
            "DER-SP (MALHA_OUT): vias estaduais/federais para contexto e filtros",
            "IBGE: limites municipais/estadual para recortes (SP)",
            "Matrizes OD (SEDE_30/50/100_AU): pontos origem-destino e rotas",
        ],
        header_color=HEADER_COLOR_BLUE,
    )

    # Metodologia — Procedimentos (1)
    add_section_slide(
        prs,
        title="Metodologia — Procedimentos (1)",
        bullets=[
            "Importar OSM (osmium/GeoPandas) e analisar tags de via",
            "Filtrar para vicinais: priorizar tertiary, unclassified, track; excluir urbano",
            "Buffer/Exclusão junto às vias DER (50 m) para evitar duplicidades",
            "Recortar ao estado de São Paulo (IBGE) e exportar GeoPackage",
        ],
        header_color=HEADER_COLOR_BLUE,
    )

    # Metodologia — Procedimentos (2)
    add_section_slide(
        prs,
        title="Metodologia — Procedimentos (2)",
        bullets=[
            "Converter matrizes OD em pontos, preservando pares (O/D)",
            "Gerar rotas e validar geometria (tratamento de linhas degeneradas)",
            "Hierarquizar rotas (sem rede): normalização (comprimento/tempo), score e classes A–E",
            "Versão alternativa (com rede): map-matching por buffer e contagem por segmento",
        ],
        header_color=HEADER_COLOR_BLUE,
    )

    # Resultados
    add_section_slide(
        prs,
        title="Resultados",
        bullets=[
            "Vicinais SP (GeoPackage): ~126k segmentos; ~166 mil km",
            "Rede composta (DER + vicinais): ~131k segmentos; ~188 mil km",
            "Rotas (ROTAS_SP1): 37.516 linhas válidas (EPSG:4326)",
            "Hierarquia de rotas (A–E) por quantis do score (comprimento/tempo)",
        ],
        header_color=HEADER_COLOR_DEFAULT,
    )
    # Resultados — Glossário de Atributos (arquivo indicado está vazio; usando atributos presentes nas rotas)
    add_section_slide(
        prs,
        title="Resultados — Glossário de Atributos",
        bullets=[
            "origin: identificador da origem (par OD)",
            "dest: identificador do destino (par OD)",
            "travel_dis (km): distância reportada da rota",
            "travel_tim (h): tempo de viagem reportado",
            "travel_t_1 (h): tempo alternativo reportado (se aplicável)",
            "avg_speed_ (km/h): velocidade média associada",
            "length_m (m): comprimento métrico calculado da geometria",
            "score (0–1): importância normalizada (comprimento/tempo)",
            "classe: faixa A–E por quantis do score",
        ],
        header_color=HEADER_COLOR_DEFAULT,
    )

    # Discussões e Limitações
    add_section_slide(
        prs,
        title="Discussões e Limitações",
        bullets=[
            "Cobertura/qualidade OSM variam regionalmente (lacunas e atributos faltantes)",
            "DER-SP usado como contexto; método buffer é aproximado (não é snapping)",
            "OD/rotas: representatividade amostral e possíveis vieses",
            "Hierarquia por quantis facilita leitura, mas depende da distribuição do score",
        ],
        header_color=HEADER_COLOR_BLUE,
    )

    # Conclusão
    add_section_slide(
        prs,
        title="Conclusão",
        bullets=[
            "Metodologia reprodutível para identificar vicinais e priorizar rotas",
            "Entregáveis em formatos abertos (GPKG, SHP, PPTX) e scripts Python",
            "Base para apoiar priorização de investimentos e planejamento",
        ],
        header_color=HEADER_COLOR_BLUE,
    )

    # Próximos Passos
    add_section_slide(
        prs,
        title="Próximos Passos",
        bullets=[
            "Refinar hierarquia: pesos calibrados e novas métricas (ex.: demanda, custo)",
            "Testar map-matching dedicado (OSRM/Valhalla) para rotas → rede",
            "Validar com bases municipais e feedback de campo",
            "Publicar documentação final (PDF) e pacote de dados",
        ],
        header_color=HEADER_COLOR_BLUE,
    )

    prs.save(SAIDA)
    print(f"✓ Apresentação salva em: {SAIDA}")

if __name__ == "__main__":
    main()
