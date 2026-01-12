"""
Script para analisar arquivo PowerPoint e extrair conteúdo e tipografia
"""
from pptx import Presentation
from pptx.util import Pt
import os

pptx_path = r'D:\ESTUDO_VICINAIS\resultados\slides\Modelo_Apresentacao.pptx'
prs = Presentation(pptx_path)

print('=' * 80)
print('ANÁLISE DO ARQUIVO POWERPOINT')
print('=' * 80)
print(f'Arquivo: {pptx_path}')
print(f'Número de slides: {len(prs.slides)}')
print(f'Largura: {prs.slide_width.inches:.2f} polegadas')
print(f'Altura: {prs.slide_height.inches:.2f} polegadas')
print()

for i, slide in enumerate(prs.slides, 1):
    print('=' * 80)
    print(f'SLIDE {i}')
    print('=' * 80)
    
    # Layout do slide
    if slide.slide_layout:
        print(f'Layout: {slide.slide_layout.name}')
    
    # Percorrer todas as shapes
    for shape in slide.shapes:
        print(f'\n  Shape: {shape.shape_type} - Nome: {shape.name}')
        
        # Se for uma shape com texto
        if shape.has_text_frame:
            for para in shape.text_frame.paragraphs:
                text = para.text.strip()
                if text:
                    if len(text) > 100:
                        print(f'    Texto: "{text[:100]}..."')
                    else:
                        print(f'    Texto: "{text}"')
                    
                    # Informações de fonte
                    for run in para.runs:
                        font = run.font
                        font_name = font.name if font.name else 'Padrão'
                        font_size = f'{font.size.pt:.1f}pt' if font.size else 'Padrão'
                        font_bold = 'Negrito' if font.bold else ''
                        font_italic = 'Itálico' if font.italic else ''
                        info = f'      Fonte: {font_name}, Tamanho: {font_size}'
                        if font_bold:
                            info += f' {font_bold}'
                        if font_italic:
                            info += f' {font_italic}'
                        print(info)
                        break  # Só primeira run para não repetir
        
        # Se for uma tabela
        if shape.has_table:
            table = shape.table
            print(f'    Tabela: {len(table.rows)} linhas x {len(table.columns)} colunas')
            for row_idx, row in enumerate(table.rows):
                row_text = []
                for cell in row.cells:
                    cell_text = cell.text[:30] if cell.text else ''
                    row_text.append(cell_text)
                print(f'      Linha {row_idx}: {row_text}')
        
        # Se for uma imagem
        if shape.shape_type == 13:  # MSO_SHAPE_TYPE.PICTURE
            print(f'    [IMAGEM]')

print('\n' + '=' * 80)
print('ANÁLISE CONCLUÍDA')
print('=' * 80)
