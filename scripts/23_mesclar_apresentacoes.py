"""
Script para mesclar conteúdo de slides de uma apresentação em outra,
mantendo o padrão visual do modelo.
"""

from pptx import Presentation
from pptx.util import Pt, Inches
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
import copy
from lxml import etree
import os

# Caminhos dos arquivos
MODELO_PATH = r"D:\ESTUDO_VICINAIS\resultados\slides\Modelo_Apresentacao.pptx"
FONTE_PATH = r"D:\ESTUDO_VICINAIS\resultados\slides\Metodologia_Identificacao_Vicinais_SP_formatado.pptx"
OUTPUT_PATH = r"D:\ESTUDO_VICINAIS\resultados\slides\Apresentacao_Final_Mesclada.pptx"


def extrair_texto_shapes(slide):
    """Extrai título e corpo de um slide."""
    textos = []
    for shape in slide.shapes:
        if shape.has_text_frame:
            texto_completo = ""
            for para in shape.text_frame.paragraphs:
                for run in para.runs:
                    texto_completo += run.text
                texto_completo += "\n"
            texto_completo = texto_completo.strip()
            if texto_completo:
                textos.append({
                    'texto': texto_completo,
                    'top': shape.top,
                    'left': shape.left,
                    'width': shape.width,
                    'height': shape.height
                })
    
    # Ordenar por posição vertical (top) - o primeiro geralmente é o título
    textos.sort(key=lambda x: x['top'])
    
    if len(textos) >= 2:
        return textos[0]['texto'], textos[1]['texto']
    elif len(textos) == 1:
        return textos[0]['texto'], ""
    else:
        return "", ""


def copiar_slide(prs, slide_index):
    """Duplica um slide existente na apresentação."""
    template_slide = prs.slides[slide_index]
    
    # Usar o mesmo layout do slide template
    slide_layout = template_slide.slide_layout
    new_slide = prs.slides.add_slide(slide_layout)
    
    # Copiar todos os shapes do template
    for shape in template_slide.shapes:
        # Clonar o elemento XML do shape
        el = shape.element
        new_el = copy.deepcopy(el)
        new_slide.shapes._spTree.insert_element_before(new_el, 'p:extLst')
    
    return new_slide


def encontrar_shape_titulo(slide):
    """Encontra o shape do título (posição mais alta com texto)."""
    shapes_texto = []
    for shape in slide.shapes:
        if shape.has_text_frame:
            texto = shape.text_frame.text.strip()
            if texto:
                shapes_texto.append((shape, shape.top))
    
    if shapes_texto:
        shapes_texto.sort(key=lambda x: x[1])
        return shapes_texto[0][0]
    return None


def encontrar_shape_corpo(slide):
    """Encontra o shape do corpo (segundo na posição vertical)."""
    shapes_texto = []
    for shape in slide.shapes:
        if shape.has_text_frame:
            texto = shape.text_frame.text.strip()
            if texto:
                shapes_texto.append((shape, shape.top))
    
    if len(shapes_texto) >= 2:
        shapes_texto.sort(key=lambda x: x[1])
        return shapes_texto[1][0]
    return None


def aplicar_texto_mantendo_formato(shape, novo_texto, is_titulo=False):
    """Aplica novo texto mantendo a formatação original."""
    if not shape.has_text_frame:
        return
    
    tf = shape.text_frame
    
    # Guardar formatação do primeiro parágrafo/run
    formato = {}
    if tf.paragraphs and tf.paragraphs[0].runs:
        run_orig = tf.paragraphs[0].runs[0]
        formato['font_name'] = run_orig.font.name
        formato['font_size'] = run_orig.font.size
        formato['font_bold'] = run_orig.font.bold
        formato['font_color'] = None
        if run_orig.font.color and run_orig.font.color.rgb:
            formato['font_color'] = run_orig.font.color.rgb
    
    # Limpar o text frame
    for para in tf.paragraphs:
        for run in para.runs:
            run.text = ""
    
    # Se é título, colocar apenas na primeira linha
    if is_titulo:
        linhas = novo_texto.split('\n')
        texto_titulo = linhas[0] if linhas else novo_texto
        
        if tf.paragraphs:
            p = tf.paragraphs[0]
            if p.runs:
                p.runs[0].text = texto_titulo
            else:
                run = p.add_run()
                run.text = texto_titulo
                if formato.get('font_name'):
                    run.font.name = formato['font_name']
                if formato.get('font_size'):
                    run.font.size = formato['font_size']
                if formato.get('font_bold') is not None:
                    run.font.bold = formato['font_bold']
                if formato.get('font_color'):
                    run.font.color.rgb = formato['font_color']
    else:
        # Para corpo, aplicar todo o texto
        linhas = novo_texto.split('\n')
        
        # Usar o primeiro parágrafo existente
        if tf.paragraphs:
            p = tf.paragraphs[0]
            if p.runs:
                p.runs[0].text = linhas[0] if linhas else ""
            else:
                run = p.add_run()
                run.text = linhas[0] if linhas else ""
                if formato.get('font_name'):
                    run.font.name = formato['font_name']
                if formato.get('font_size'):
                    run.font.size = formato['font_size']
        
        # Adicionar linhas restantes como novos parágrafos
        for linha in linhas[1:]:
            p = tf.add_paragraph()
            run = p.add_run()
            run.text = linha
            if formato.get('font_name'):
                run.font.name = formato['font_name']
            if formato.get('font_size'):
                run.font.size = formato['font_size']


def main():
    print("=" * 60)
    print("MESCLANDO APRESENTAÇÕES")
    print("=" * 60)
    
    # Carregar apresentações
    print(f"\nCarregando modelo: {MODELO_PATH}")
    prs_modelo = Presentation(MODELO_PATH)
    
    print(f"Carregando fonte: {FONTE_PATH}")
    prs_fonte = Presentation(FONTE_PATH)
    
    print(f"\nSlides no modelo: {len(prs_modelo.slides)}")
    print(f"Slides na fonte: {len(prs_fonte.slides)}")
    
    # Slide modelo é o índice 2 (slide 3)
    slide_modelo_idx = 2
    
    # Slides a copiar da fonte: índices 2 a 15 (slides 3 a 16)
    slides_fonte_indices = list(range(2, len(prs_fonte.slides)))
    
    print(f"\nSlide modelo (índice {slide_modelo_idx}): slide {slide_modelo_idx + 1}")
    print(f"Slides a importar: {len(slides_fonte_indices)} slides (3 a {len(prs_fonte.slides)})")
    
    # Extrair conteúdo dos slides fonte
    conteudos_fonte = []
    for idx in slides_fonte_indices:
        slide = prs_fonte.slides[idx]
        titulo, corpo = extrair_texto_shapes(slide)
        conteudos_fonte.append({
            'slide_num': idx + 1,
            'titulo': titulo,
            'corpo': corpo
        })
        print(f"  Slide {idx + 1}: '{titulo[:50]}...' " if len(titulo) > 50 else f"  Slide {idx + 1}: '{titulo}'")
    
    # Obter o layout do slide modelo
    slide_modelo = prs_modelo.slides[slide_modelo_idx]
    layout_modelo = slide_modelo.slide_layout
    
    # Extrair informações de formatação do slide modelo
    print("\n" + "-" * 40)
    print("Analisando slide modelo...")
    
    # Encontrar shapes de título e corpo no modelo
    shape_titulo_modelo = encontrar_shape_titulo(slide_modelo)
    shape_corpo_modelo = encontrar_shape_corpo(slide_modelo)
    
    if shape_titulo_modelo:
        print(f"  Título encontrado: '{shape_titulo_modelo.text}'")
    if shape_corpo_modelo:
        print(f"  Corpo encontrado: '{shape_corpo_modelo.text[:50]}...' " if len(shape_corpo_modelo.text) > 50 else f"  Corpo encontrado: '{shape_corpo_modelo.text}'")
    
    # Guardar posições e tamanhos do modelo
    titulo_props = {
        'left': shape_titulo_modelo.left if shape_titulo_modelo else Inches(0.5),
        'top': shape_titulo_modelo.top if shape_titulo_modelo else Inches(0.5),
        'width': shape_titulo_modelo.width if shape_titulo_modelo else Inches(9),
        'height': shape_titulo_modelo.height if shape_titulo_modelo else Inches(1)
    }
    
    corpo_props = {
        'left': shape_corpo_modelo.left if shape_corpo_modelo else Inches(0.5),
        'top': shape_corpo_modelo.top if shape_corpo_modelo else Inches(1.5),
        'width': shape_corpo_modelo.width if shape_corpo_modelo else Inches(9),
        'height': shape_corpo_modelo.height if shape_corpo_modelo else Inches(5)
    }
    
    # Extrair formatação do título do modelo
    formato_titulo = {}
    if shape_titulo_modelo and shape_titulo_modelo.has_text_frame:
        tf = shape_titulo_modelo.text_frame
        if tf.paragraphs and tf.paragraphs[0].runs:
            run = tf.paragraphs[0].runs[0]
            formato_titulo['font_name'] = run.font.name or 'Montserrat'
            formato_titulo['font_size'] = run.font.size or Pt(54)
            formato_titulo['font_bold'] = run.font.bold
            if run.font.color and run.font.color.rgb:
                formato_titulo['font_color'] = run.font.color.rgb
    
    # Extrair formatação do corpo do modelo
    formato_corpo = {}
    if shape_corpo_modelo and shape_corpo_modelo.has_text_frame:
        tf = shape_corpo_modelo.text_frame
        if tf.paragraphs and tf.paragraphs[0].runs:
            run = tf.paragraphs[0].runs[0]
            formato_corpo['font_name'] = run.font.name or 'Verdana'
            formato_corpo['font_size'] = run.font.size or Pt(16)
            formato_corpo['font_bold'] = run.font.bold
            if run.font.color and run.font.color.rgb:
                formato_corpo['font_color'] = run.font.color.rgb
    
    print(f"\n  Formato título: {formato_titulo}")
    print(f"  Formato corpo: {formato_corpo}")
    
    # Criar novos slides baseados no modelo
    print("\n" + "-" * 40)
    print("Criando novos slides...")
    
    for i, conteudo in enumerate(conteudos_fonte):
        # Adicionar novo slide usando o mesmo layout
        new_slide = prs_modelo.slides.add_slide(layout_modelo)
        
        # Copiar todos os shapes do slide modelo para o novo slide
        # Primeiro, remover shapes existentes do novo slide (exceto placeholders essenciais)
        shapes_to_remove = []
        for shape in new_slide.shapes:
            if not shape.is_placeholder:
                shapes_to_remove.append(shape)
        
        # Agora copiar shapes do modelo
        for shape in slide_modelo.shapes:
            el = shape.element
            new_el = copy.deepcopy(el)
            new_slide.shapes._spTree.insert_element_before(new_el, 'p:extLst')
        
        # Encontrar shapes de título e corpo no novo slide
        shape_titulo_novo = encontrar_shape_titulo(new_slide)
        shape_corpo_novo = encontrar_shape_corpo(new_slide)
        
        # Aplicar conteúdo
        if shape_titulo_novo:
            aplicar_texto_mantendo_formato(shape_titulo_novo, conteudo['titulo'], is_titulo=True)
        
        if shape_corpo_novo:
            aplicar_texto_mantendo_formato(shape_corpo_novo, conteudo['corpo'], is_titulo=False)
        
        novo_num = len(prs_modelo.slides)
        print(f"  Slide {novo_num} criado: '{conteudo['titulo'][:40]}...' " if len(conteudo['titulo']) > 40 else f"  Slide {novo_num} criado: '{conteudo['titulo']}'")
    
    # Salvar apresentação
    print("\n" + "-" * 40)
    print(f"Salvando em: {OUTPUT_PATH}")
    prs_modelo.save(OUTPUT_PATH)
    
    print("\n" + "=" * 60)
    print("CONCLUÍDO!")
    print(f"Total de slides na apresentação final: {len(prs_modelo.slides)}")
    print("=" * 60)


if __name__ == "__main__":
    main()
