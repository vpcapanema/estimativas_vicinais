#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Injeta conteúdo do arquivo 'Metodologia_Identificacao_Vicinais_SP_formatado.pptx' (a partir do slide 3)
no arquivo 'Modelo_Apresentacao.pptx', duplicando o slide 3 do modelo para cada slide origem e
inserindo após o slide 6, 7, 8, ... conforme instruções. Mantém a formatação do modelo para títulos.

Uso:
  D:/ESTUDO_VICINAIS/.venv/Scripts/python.exe scripts/22_injetar_conteudo_modelo.py
"""

from copy import deepcopy
from pathlib import Path
from pptx import Presentation
from pptx.shapes.base import BaseShape
from pptx.util import Inches

BASE = Path(r"D:\ESTUDO_VICINAIS")
ARQ_MODELO = BASE / "resultados" / "slides" / "Modelo_Apresentacao.pptx"
ARQ_ORIGEM = BASE / "resultados" / "slides" / "Metodologia_Identificacao_Vicinais_SP_formatado.pptx"


def slide_add_empty_with_layout(prs: Presentation, layout):
    return prs.slides.add_slide(layout)


def clone_shapes(src_slide, dst_slide):
    # Copia shapes via XML (mantém visual)
    spTree = dst_slide.shapes._spTree
    for shape in src_slide.shapes:
        newel = deepcopy(shape.element)
        spTree.insert_element_before(newel, 'p:extLst')


def insert_slide_at(prs: Presentation, slide, index: int):
    # Move o slide recém-adicionado (último) para a posição index
    sldIdLst = prs.slides._sldIdLst  # noqa
    sldId = sldIdLst[-1]
    sldIdLst.remove(sldId)
    sldIdLst.insert(index, sldId)


def find_title_shape(slide, placeholder_text="Título slide"):
    # 1) Procurar shape cujo texto contenha "Título slide"
    title_candidates = []
    for shp in slide.shapes:
        if hasattr(shp, "text_frame") and shp.text_frame and shp.text:
            txt = shp.text.strip()
            if placeholder_text in txt:
                title_candidates.append((shp.top, shp))
    if title_candidates:
        title_candidates.sort(key=lambda x: x[0])
        return title_candidates[0][1]
    # 2) fallback: shape de texto mais ao topo
    text_shapes = []
    for shp in slide.shapes:
        if hasattr(shp, "text_frame") and shp.text_frame and shp.text.strip():
            text_shapes.append((shp.top, shp))
    if text_shapes:
        text_shapes.sort(key=lambda x: x[0])
        return text_shapes[0][1]
    return None


def set_title_text_keep_format(shape: BaseShape, new_text: str):
    # Tenta substituir o texto mantendo formatação do primeiro run
    if not hasattr(shape, "text_frame") or shape.text_frame is None:
        return
    tf = shape.text_frame
    if not tf.paragraphs:
        shape.text = new_text
        return
    p = tf.paragraphs[0]
    # Garantir pelo menos um run
    if not p.runs:
        run = p.add_run()
        run.text = new_text
        return
    # Substituir o texto do primeiro run e limpar runs extras
    p.runs[0].text = new_text
    for r in p.runs[1:]:
        r.text = ""
    # Limpar demais parágrafos
    for extra_p in tf.paragraphs[1:]:
        for r in extra_p.runs:
            r.text = ""


def get_source_title_and_body(src_slide):
    # Pega shapes de texto, ordena por top, usa o de topo como título e o restante como corpo
    items = []
    for shp in src_slide.shapes:
        if hasattr(shp, "text_frame") and shp.text_frame and shp.text:
            txt = shp.text.strip()
            if txt:
                items.append((shp.top, txt))
    if not items:
        return "", ""
    items.sort(key=lambda x: x[0])
    title = items[0][0]  # top value
    title_txt = items[0][1].splitlines()[0][:200]
    body_parts = [it[1] for it in items[1:]]
    body_txt = "\n\n".join(body_parts)
    return title_txt, body_txt


def find_body_shape(slide, title_shape):
    # Busca o primeiro shape de texto diferente do título; se não houver, retorna None
    for shp in slide.shapes:
        if shp == title_shape:
            continue
        if hasattr(shp, "text_frame") and shp.text_frame is not None:
            return shp
    return None


def set_body_text(shape: BaseShape, body_text: str):
    if shape is None:
        return False
    tf = shape.text_frame
    if tf is None:
        return False
    tf.clear()
    for i, para in enumerate(body_text.splitlines()):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = para
        p.level = 0
    return True


def add_fallback_body_textbox(slide, text: str):
    # Cria uma caixa de texto padrão abaixo do título
    left = Inches(1.0)
    top = Inches(2.2)
    width = Inches(10.0)
    height = Inches(4.5)
    tb = slide.shapes.add_textbox(left, top, width, height)
    tf = tb.text_frame
    tf.clear()
    for i, line in enumerate(text.splitlines()):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = line
    return tb


def main():
    prs_modelo = Presentation(ARQ_MODELO)
    prs_src = Presentation(ARQ_ORIGEM)

    # Validar índice do slide-modelo (slide 3 => índice 2)
    idx_slide_modelo = 2
    slide_modelo = prs_modelo.slides[idx_slide_modelo]

    # Inserção começa após o slide 6 (1-based); índice = 5 (0-based). Mas inserimos NOVOS como 7,8,...
    insert_after_index = 6  # queremos colocar como novo slide 7 (0-based insert index 6)
    current_insert_index = insert_after_index

    # Fonte começa no slide 3 (1-based) => índice 2 (0-based)
    for src_idx in range(2, len(prs_src.slides)):
        src_slide = prs_src.slides[src_idx]
        # 1) Criar slide vazio com mesmo layout do slide-modelo
        new_slide = slide_add_empty_with_layout(prs_modelo, slide_modelo.slide_layout)
        # 2) Clonar shapes do slide-modelo
        clone_shapes(slide_modelo, new_slide)
        # 3) Mover novo slide para a posição desejada
        insert_slide_at(prs_modelo, new_slide, current_insert_index)

        # 4) Extrair título e corpo do slide de origem
        title_txt, body_txt = get_source_title_and_body(src_slide)

        # 5) Substituir título mantendo a formatação
        title_shape = find_title_shape(new_slide, placeholder_text="Título slide")
        if title_shape is None:
            # fallback: usar shape de topo
            title_shape = find_title_shape(new_slide, placeholder_text="")
        if title_shape is not None and title_txt:
            set_title_text_keep_format(title_shape, title_txt)

        # 6) Definir corpo
        body_shape = find_body_shape(new_slide, title_shape)
        placed = False
        if body_txt:
            placed = set_body_text(body_shape, body_txt)
            if not placed:
                add_fallback_body_textbox(new_slide, body_txt)

        # Avançar a posição de inserção para o próximo (após o que acabamos de inserir)
        current_insert_index += 1

    try:
        prs_modelo.save(ARQ_MODELO)
        print("✓ Conteúdo injetado e arquivo salvo:", ARQ_MODELO)
    except PermissionError:
        alt = ARQ_MODELO.with_name(ARQ_MODELO.stem + "_injetado" + ARQ_MODELO.suffix)
        prs_modelo.save(alt)
        print("⚠ Arquivo original estava aberto/bloqueado. Salvo como:", alt)


if __name__ == "__main__":
    main()
