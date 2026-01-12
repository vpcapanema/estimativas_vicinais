"""
Script para mesclar slides do arquivo de metodologia no modelo de apresentação.
Mantém a formatação visual do modelo (Montserrat 54pt para título).
"""
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.shapes import MSO_SHAPE_TYPE
import copy

# Caminhos dos arquivos
modelo_path = r'D:\ESTUDO_VICINAIS\resultados\slides\Modelo_Apresentacao.pptx'
origem_path = r'D:\ESTUDO_VICINAIS\resultados\slides\Metodologia_Identificacao_Vicinais_SP_formatado.pptx'
saida_path = r'D:\ESTUDO_VICINAIS\resultados\slides\Apresentacao_Final.pptx'

# Carregar apresentações
print("Carregando apresentações...")
modelo = Presentation(modelo_path)
origem = Presentation(origem_path)

print(f"Modelo: {len(modelo.slides)} slides")
print(f"Origem: {len(origem.slides)} slides")

# Função para extrair conteúdo de um slide da origem
def extrair_conteudo_slide(slide):
    """Extrai título e corpo de um slide."""
    titulo = ""
    corpo = []
    
    for shape in slide.shapes:
        if shape.has_text_frame:
            for para in shape.text_frame.paragraphs:
                text = para.text.strip()
                if text:
                    # Primeiro texto não vazio é o título
                    if not titulo:
                        titulo = text
                    else:
                        corpo.append(text)
    
    return titulo, corpo

# Função para duplicar um slide
def duplicar_slide(prs, slide_index):
    """Duplica um slide e retorna o novo slide."""
    template_slide = prs.slides[slide_index]
    slide_layout = template_slide.slide_layout
    
    # Criar novo slide com o mesmo layout
    new_slide = prs.slides.add_slide(slide_layout)
    
    # Copiar todas as shapes do template
    for shape in template_slide.shapes:
        # Clonar o elemento XML da shape
        el = shape.element
        new_el = copy.deepcopy(el)
        new_slide.shapes._spTree.insert_element_before(new_el, 'p:extLst')
    
    return new_slide

# Função para encontrar e atualizar título no slide
def atualizar_slide(slide, novo_titulo, novo_corpo):
    """Atualiza o título e adiciona conteúdo ao corpo do slide."""
    titulo_atualizado = False
    corpo_shape = None
    
    for shape in slide.shapes:
        if shape.has_text_frame:
            for para in shape.text_frame.paragraphs:
                text = para.text.strip()
                # Encontrar o placeholder de título
                if text == "Título slide" and not titulo_atualizado:
                    # Manter formatação, só trocar texto
                    for run in para.runs:
                        run.text = novo_titulo
                    titulo_atualizado = True
                    print(f"  Título atualizado: {novo_titulo}")
                    break
    
    # Adicionar corpo do texto (criar nova caixa de texto se necessário)
    if novo_corpo:
        # Procurar se já existe uma caixa de texto para o corpo
        # ou criar uma nova
        from pptx.util import Inches, Pt
        from pptx.enum.text import PP_ALIGN
        
        # Posição e tamanho da caixa de texto do corpo
        left = Inches(0.5)
        top = Inches(2.0)
        width = Inches(12.3)
        height = Inches(5.0)
        
        # Criar caixa de texto para o corpo
        txBox = slide.shapes.add_textbox(left, top, width, height)
        tf = txBox.text_frame
        tf.word_wrap = True
        
        # Adicionar cada linha do corpo
        for i, linha in enumerate(novo_corpo):
            if i == 0:
                p = tf.paragraphs[0]
            else:
                p = tf.add_paragraph()
            
            run = p.add_run()
            run.text = linha
            run.font.name = "Verdana"
            run.font.size = Pt(16)

# Criar nova apresentação baseada no modelo
print("\nCriando apresentação final...")

# Abrir modelo novamente para preservar estrutura
resultado = Presentation(modelo_path)

# Slides do modelo:
# 0: Capa
# 1: Template Lorem ipsum  
# 2: Template "Título slide" (este é o template)
# 3: Contexto
# 4: Questão
# 5: Objetivos
# 6: Obrigado

# Posição onde inserir novos slides (antes do "Obrigado")
# O slide "Obrigado" está na posição 6 (índice)

# Extrair conteúdo dos slides da origem (a partir do slide 3, índice 2)
slides_origem = []
for i in range(2, len(origem.slides)):  # Slides 3 a 16 (índices 2 a 15)
    titulo, corpo = extrair_conteudo_slide(origem.slides[i])
    slides_origem.append({
        'titulo': titulo,
        'corpo': corpo,
        'indice_origem': i + 1  # Número do slide (1-based)
    })
    print(f"Slide {i+1} origem: '{titulo}' ({len(corpo)} linhas de corpo)")

# Agora precisamos:
# 1. Duplicar o slide 3 (índice 2) do modelo
# 2. Inserir após o slide 6 (Objetivos)
# 3. Preencher com conteúdo

print(f"\nTotal de slides a adicionar: {len(slides_origem)}")

# Para fazer isso corretamente, vamos trabalhar com XML
# python-pptx não tem método nativo para duplicar slides facilmente

from pptx.opc.constants import RELATIONSHIP_TYPE as RT
import copy

def duplicate_slide_properly(pres, index):
    """Duplica um slide preservando toda a formatação."""
    source = pres.slides[index]
    
    # Usar o mesmo layout
    blank_slide_layout = source.slide_layout
    dest = pres.slides.add_slide(blank_slide_layout)
    
    # Remover shapes padrão do novo slide
    for shape in list(dest.shapes):
        sp = shape.element
        sp.getparent().remove(sp)
    
    # Copiar todas as shapes do slide original
    for shape in source.shapes:
        el = copy.deepcopy(shape.element)
        dest.shapes._spTree.append(el)
    
    return dest

# Criar apresentação final
print("\n" + "="*60)
print("Processando slides...")
print("="*60)

# Vamos usar uma abordagem diferente: criar os slides e depois reorganizar
novos_slides = []

for i, dados in enumerate(slides_origem):
    print(f"\nProcessando slide {i+1}/{len(slides_origem)}: {dados['titulo']}")
    
    # Duplicar slide template (índice 2)
    novo_slide = duplicate_slide_properly(resultado, 2)
    
    # Atualizar título e corpo
    titulo_encontrado = False
    for shape in novo_slide.shapes:
        if shape.has_text_frame:
            for para in shape.text_frame.paragraphs:
                if "Título slide" in para.text:
                    # Substituir texto mantendo formatação
                    for run in para.runs:
                        if "Título slide" in run.text:
                            run.text = run.text.replace("Título slide", dados['titulo'])
                            titulo_encontrado = True
                            break
                    if titulo_encontrado:
                        break
        if titulo_encontrado:
            break
    
    # Se não encontrou via runs, tentar diretamente
    if not titulo_encontrado:
        for shape in novo_slide.shapes:
            if shape.has_text_frame:
                if "Título slide" in shape.text:
                    # Encontrou o shape com o título
                    for para in shape.text_frame.paragraphs:
                        for run in para.runs:
                            run.text = dados['titulo']
                        break
                    break
    
    # Adicionar conteúdo do corpo
    if dados['corpo']:
        from pptx.enum.text import PP_ALIGN
        
        left = Inches(0.5)
        top = Inches(2.2)
        width = Inches(12.3)
        height = Inches(4.8)
        
        txBox = novo_slide.shapes.add_textbox(left, top, width, height)
        tf = txBox.text_frame
        tf.word_wrap = True
        
        for j, linha in enumerate(dados['corpo']):
            if j == 0:
                p = tf.paragraphs[0]
            else:
                p = tf.add_paragraph()
            
            run = p.add_run()
            run.text = linha
            run.font.name = "Verdana"
            run.font.size = Pt(16)
    
    print(f"  ✓ Slide criado: {dados['titulo']}")

# Agora precisamos reorganizar: mover o slide "Obrigado" para o final
# O slide "Obrigado" originalmente era o índice 6, mas agora há mais slides

print("\n" + "="*60)
print("Reorganizando slides...")
print("="*60)

# Estrutura atual após adicionar os novos slides:
# 0: Capa
# 1: Template Lorem ipsum
# 2: Template "Título slide" 
# 3: Contexto
# 4: Questão
# 5: Objetivos
# 6: Obrigado
# 7+: Novos slides adicionados

# Precisamos mover os novos slides para antes do "Obrigado"
# Como python-pptx não suporta mover slides diretamente, vamos usar XML

def mover_slide(pres, old_index, new_index):
    """Move um slide de uma posição para outra."""
    xml_slides = pres.slides._sldIdLst
    slides = list(xml_slides)
    
    # Remover da posição antiga
    slide = slides[old_index]
    xml_slides.remove(slide)
    
    # Inserir na nova posição
    if new_index >= len(slides) - 1:
        xml_slides.append(slide)
    else:
        xml_slides.insert(new_index, slide)

# O slide "Obrigado" está no índice 6
# Os novos slides foram adicionados após ele (índices 7 em diante)
# Precisamos mover o "Obrigado" para o final

total_slides = len(resultado.slides)
print(f"Total de slides agora: {total_slides}")

# Mover "Obrigado" (índice 6) para o final
# Fazemos isso movendo cada novo slide para antes do "Obrigado"
# Ou seja, mover o slide 7 para posição 7, slide 8 para 8, etc.
# Na verdade, precisamos mover o "Obrigado" para o final

# Vamos mover o slide de índice 6 para o final
if total_slides > 7:
    print("Movendo slide 'Obrigado' para o final...")
    # Mover slide 6 para a última posição
    mover_slide(resultado, 6, total_slides - 1)
    print("  ✓ Slide 'Obrigado' movido para o final")

# Salvar resultado
print(f"\nSalvando em: {saida_path}")
resultado.save(saida_path)

print("\n" + "="*60)
print("PROCESSAMENTO CONCLUÍDO!")
print("="*60)
print(f"Arquivo gerado: {saida_path}")
print(f"Total de slides: {len(resultado.slides)}")
