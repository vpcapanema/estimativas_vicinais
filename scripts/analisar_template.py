#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ANALISAR TEMPLATE POWERPOINT - EXTRAIR PADRÕES
"""

from pathlib import Path
from pptx import Presentation
from pptx.util import Pt
from pptx.dml.color import RGBColor
import json

print("="*70)
print("ANÁLISE DE TEMPLATE POWERPOINT")
print("="*70)

template_path = Path("D:/ESTUDO_VICINAIS/DOCs/ApresentacaoPLI-ForunsRegionais&Contribuicoes-DER.pptx")
prs = Presentation(template_path)

print(f"\nArquivo: {template_path.name}")
print(f"Slides: {len(prs.slides)}")
print(f"Layouts: {len(prs.slide_layouts)}")
print(f"Dimensões: {prs.slide_width.inches:.2f}\" x {prs.slide_height.inches:.2f}\"")

# ===== ANÁLISE DE LAYOUTS =====
print("\n" + "="*70)
print("LAYOUTS DISPONÍVEIS")
print("="*70)

for idx, layout in enumerate(prs.slide_layouts):
    print(f"\nLayout {idx}: {layout.name}")
    print(f"  Placeholders: {len(layout.placeholders)}")
    
    for ph_idx, placeholder in enumerate(layout.placeholders):
        print(f"    [{ph_idx}] {placeholder.name} - Tipo: {placeholder.placeholder_format.type}")

# ===== ANÁLISE DE CORES E FONTES DOS SLIDES =====
print("\n" + "="*70)
print("ANÁLISE DE CORES E FONTES NOS SLIDES EXISTENTES")
print("="*70)

cores_encontradas = set()
fontes_encontradas = set()
tamanhos_fonte = set()

for slide_idx, slide in enumerate(prs.slides):
    print(f"\n--- SLIDE {slide_idx + 1} ---")
    
    # Verificar background
    if slide.background.fill.type == 1:  # SOLID
        try:
            bg_color = slide.background.fill.fore_color.rgb
            print(f"Background: RGB({bg_color[0]}, {bg_color[1]}, {bg_color[2]})")
            cores_encontradas.add(f"RGB({bg_color[0]}, {bg_color[1]}, {bg_color[2]})")
        except:
            print(f"Background: tipo {slide.background.fill.type}")
    
    # Analisar shapes
    for shape_idx, shape in enumerate(slide.shapes):
        # Verificar se tem texto
        if hasattr(shape, "text_frame"):
            for paragraph in shape.text_frame.paragraphs:
                for run in paragraph.runs:
                    # Fonte
                    if run.font.name:
                        fontes_encontradas.add(run.font.name)
                    
                    # Tamanho
                    if run.font.size:
                        tamanhos_fonte.add(run.font.size.pt)
                    
                    # Cor
                    if run.font.color.type == 1:  # RGB
                        try:
                            rgb = run.font.color.rgb
                            cores_encontradas.add(f"RGB({rgb[0]}, {rgb[1]}, {rgb[2]})")
                        except:
                            pass
                    
                    # Mostrar sample
                    if run.text.strip():
                        fonte_info = run.font.name or "padrão"
                        tamanho_info = f"{run.font.size.pt}pt" if run.font.size else "padrão"
                        bold_info = "Negrito" if run.font.bold else ""
                        
                        try:
                            if run.font.color.type == 1:
                                cor_rgb = run.font.color.rgb
                                cor_info = f"RGB({cor_rgb[0]}, {cor_rgb[1]}, {cor_rgb[2]})"
                            else:
                                cor_info = "theme color"
                        except:
                            cor_info = "padrão"
                        
                        texto_sample = run.text[:50].replace('\n', ' ')
                        print(f"  Texto: '{texto_sample}'")
                        print(f"    Fonte: {fonte_info} | Tamanho: {tamanho_info} | {bold_info} | Cor: {cor_info}")

# ===== ANÁLISE DO SLIDE MASTER =====
print("\n" + "="*70)
print("SLIDE MASTER")
print("="*70)

master = prs.slide_master
print(f"Nome: {master.name}")

# Theme colors
print("\n--- THEME COLORS ---")
try:
    theme = prs.part.package.part_related_by("http://schemas.openxmlformats.org/officeDocument/2006/relationships/theme")
    print("Theme encontrado!")
except:
    print("Theme não acessível via API")

# ===== RESUMO =====
print("\n" + "="*70)
print("RESUMO - PADRÕES IDENTIFICADOS")
print("="*70)

print("\n--- CORES ENCONTRADAS ---")
for cor in sorted(cores_encontradas):
    print(f"  • {cor}")

print("\n--- FONTES ENCONTRADAS ---")
for fonte in sorted(fontes_encontradas):
    print(f"  • {fonte}")

print("\n--- TAMANHOS DE FONTE ---")
for tamanho in sorted(tamanhos_fonte):
    print(f"  • {tamanho:.0f}pt")

# ===== ANÁLISE DETALHADA DE SHAPES =====
print("\n" + "="*70)
print("ANÁLISE DETALHADA DE SHAPES E POSICIONAMENTO")
print("="*70)

for slide_idx, slide in enumerate(prs.slides):
    print(f"\n--- SLIDE {slide_idx + 1} ---")
    
    for shape in slide.shapes:
        print(f"\n  Shape: {shape.name}")
        print(f"    Tipo: {shape.shape_type}")
        print(f"    Posição: ({shape.left.inches:.2f}\", {shape.top.inches:.2f}\")")
        print(f"    Tamanho: {shape.width.inches:.2f}\" x {shape.height.inches:.2f}\"")
        
        # Se for shape com preenchimento
        if hasattr(shape, 'fill'):
            if shape.fill.type == 1:  # SOLID
                try:
                    fill_color = shape.fill.fore_color.rgb
                    print(f"    Preenchimento: RGB({fill_color[0]}, {fill_color[1]}, {fill_color[2]})")
                except:
                    print(f"    Preenchimento: tipo {shape.fill.type}")

print("\n" + "="*70)
print("✓ ANÁLISE CONCLUÍDA")
print("="*70)
