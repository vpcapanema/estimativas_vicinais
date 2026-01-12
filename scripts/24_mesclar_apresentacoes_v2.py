"""
Script para mesclar conteúdo de slides de uma apresentação em outra,
mantendo o padrão visual do modelo e adicionando corpo de texto.
"""

from pptx import Presentation
from pptx.util import Pt, Inches, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
import copy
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
                linha = ""
                for run in para.runs:
                    linha += run.text
                if linha.strip():
                    texto_completo += linha + "\n"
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
        # Combinar todos os textos após o primeiro como corpo
        corpo_textos = [t['texto'] for t in textos[1:]]
        corpo = "\n\n".join(corpo_textos)
        return textos[0]['texto'], corpo
    elif len(textos) == 1:
        return textos[0]['texto'], ""
    else:
        return "", ""


def encontrar_shape_por_texto(slide, texto_busca):
    """Encontra um shape pelo texto contido."""
    for shape in slide.shapes:
        if shape.has_text_frame:
            if texto_busca.lower() in shape.text.lower():
                return shape
    return None


def aplicar_texto_em_shape(shape, novo_texto, font_name='Montserrat', font_size=Pt(54), 
                           font_bold=True, font_color=None):
    """Aplica texto em um shape mantendo/definindo formatação."""
    if not shape.has_text_frame:
        return
    
    tf = shape.text_frame
    
    # Limpar texto existente
    for para in tf.paragraphs:
        para.clear()
    
    # Definir texto no primeiro parágrafo
    if tf.paragraphs:
        p = tf.paragraphs[0]
        run = p.add_run()
        run.text = novo_texto.split('\n')[0]  # Apenas primeira linha para título
        run.font.name = font_name
        run.font.size = font_size
        run.font.bold = font_bold
        if font_color:
            run.font.color.rgb = font_color


def adicionar_caixa_corpo(slide, texto, left, top, width, height, 
                          font_name='Verdana', font_size=Pt(16)):
    """Adiciona uma caixa de texto para o corpo do slide."""
    from pptx.util import Emu
    
    # Adicionar textbox
    txBox = slide.shapes.add_textbox(left, top, width, height)
    tf = txBox.text_frame
    tf.word_wrap = True
    
    # Dividir texto em linhas/parágrafos
    linhas = texto.split('\n')
    
    for i, linha in enumerate(linhas):
        if i == 0:
            p = tf.paragraphs[0]
        else:
            p = tf.add_paragraph()
        
        run = p.add_run()
        run.text = linha
        run.font.name = font_name
        run.font.size = font_size
        run.font.color.rgb = RGBColor(0, 0, 0)  # Preto


def main():
    print("=" * 60)
    print("MESCLANDO APRESENTAÇÕES - V2")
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
    slide_modelo = prs_modelo.slides[slide_modelo_idx]
    layout_modelo = slide_modelo.slide_layout
    
    # Analisar slide 4 do modelo para obter referência do corpo
    slide_ref_corpo = prs_modelo.slides[3]  # Slide 4 - "Contexto"
    
    # Encontrar shape do corpo no slide de referência
    shape_corpo_ref = None
    for shape in slide_ref_corpo.shapes:
        if shape.has_text_frame and "Sistema Rodoviáro" in shape.text:
            shape_corpo_ref = shape
            break
    
    # Propriedades do corpo baseadas no slide de referência
    if shape_corpo_ref:
        corpo_left = shape_corpo_ref.left
        corpo_top = shape_corpo_ref.top
        corpo_width = shape_corpo_ref.width
        corpo_height = shape_corpo_ref.height
        print(f"\nReferência de corpo encontrada no slide 4")
        print(f"  Posição: left={corpo_left}, top={corpo_top}")
        print(f"  Tamanho: width={corpo_width}, height={corpo_height}")
    else:
        # Valores padrão se não encontrar
        corpo_left = Inches(0.5)
        corpo_top = Inches(1.8)
        corpo_width = Inches(9)
        corpo_height = Inches(5)
        print("\nUsando valores padrão para posição do corpo")
    
    # Encontrar shape do título no slide modelo
    shape_titulo_modelo = None
    for shape in slide_modelo.shapes:
        if shape.has_text_frame and "Título slide" in shape.text:
            shape_titulo_modelo = shape
            break
    
    if shape_titulo_modelo:
        print(f"\nShape de título encontrado: 'Título slide'")
        titulo_left = shape_titulo_modelo.left
        titulo_top = shape_titulo_modelo.top
        titulo_width = shape_titulo_modelo.width
        titulo_height = shape_titulo_modelo.height
    
    # Slides a copiar da fonte: índices 2 a 15 (slides 3 a 16)
    slides_fonte_indices = list(range(2, len(prs_fonte.slides)))
    
    print(f"\nSlides a importar: {len(slides_fonte_indices)} slides (3 a {len(prs_fonte.slides)})")
    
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
        titulo_preview = titulo[:50] + '...' if len(titulo) > 50 else titulo
        corpo_preview = f" ({len(corpo)} chars)" if corpo else " (sem corpo)"
        print(f"  Slide {idx + 1}: '{titulo_preview}'{corpo_preview}")
    
    # Criar novos slides
    print("\n" + "-" * 40)
    print("Criando novos slides...")
    
    for i, conteudo in enumerate(conteudos_fonte):
        # Adicionar novo slide usando o mesmo layout
        new_slide = prs_modelo.slides.add_slide(layout_modelo)
        
        # Copiar shapes do slide modelo
        for shape in slide_modelo.shapes:
            el = shape.element
            new_el = copy.deepcopy(el)
            new_slide.shapes._spTree.insert_element_before(new_el, 'p:extLst')
        
        # Encontrar e atualizar o shape do título
        shape_titulo = None
        for shape in new_slide.shapes:
            if shape.has_text_frame and "Título slide" in shape.text:
                shape_titulo = shape
                break
        
        if shape_titulo:
            # Aplicar título mantendo formatação
            aplicar_texto_em_shape(
                shape_titulo, 
                conteudo['titulo'],
                font_name='Montserrat',
                font_size=Pt(54),
                font_bold=True,
                font_color=RGBColor(92, 183, 92)  # Verde do modelo
            )
        
        # Adicionar corpo se existir
        if conteudo['corpo']:
            adicionar_caixa_corpo(
                new_slide,
                conteudo['corpo'],
                corpo_left,
                corpo_top,
                corpo_width,
                corpo_height,
                font_name='Verdana',
                font_size=Pt(16)
            )
        
        novo_num = len(prs_modelo.slides)
        titulo_preview = conteudo['titulo'][:40] + '...' if len(conteudo['titulo']) > 40 else conteudo['titulo']
        print(f"  Slide {novo_num} criado: '{titulo_preview}'")
    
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
