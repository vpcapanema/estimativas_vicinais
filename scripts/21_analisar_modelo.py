#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Analisa um arquivo PowerPoint e relata conteúdo e tipografia por slide.

Uso:
  D:/ESTUDO_VICINAIS/.venv/Scripts/python.exe scripts/21_analisar_modelo.py "D:/ESTUDO_VICINAIS/resultados/slides/Modelo_Apresentacao.pptx"
"""

from pathlib import Path
import sys
from pptx import Presentation

def summarize_slide(slide, idx: int):
    info = {
        "index": idx + 1,
        "layout": getattr(slide.slide_layout, "name", ""),
        "placeholders": [],
        "shapes": [],
    }
    # Placeholders
    for shp in slide.placeholders:
        ph = {
            "name": shp.name,
            "type": getattr(getattr(shp, "placeholder_format", None), "type", None),
            "text": None,
            "fonts": [],
            "sizes": [],
        }
        if hasattr(shp, "text_frame") and shp.text_frame is not None:
            texts = []
            fonts = set()
            sizes = set()
            for p in shp.text_frame.paragraphs:
                for r in p.runs:
                    t = (r.text or "").strip()
                    if t:
                        texts.append(t)
                    if r.font is not None:
                        if r.font.name:
                            fonts.add(r.font.name)
                        if r.font.size:
                            try:
                                sizes.add(int(r.font.size.pt))
                            except Exception:
                                pass
            ph["text"] = " | ".join(texts)[:400]
            ph["fonts"] = sorted(fonts)
            ph["sizes"] = sorted(sizes)
        info["placeholders"].append(ph)

    # Other shapes with text
    for shp in slide.shapes:
        if shp in slide.placeholders:
            continue
        if hasattr(shp, "text_frame") and shp.text_frame is not None:
            texts = []
            fonts = set()
            sizes = set()
            for p in shp.text_frame.paragraphs:
                for r in p.runs:
                    t = (r.text or "").strip()
                    if t:
                        texts.append(t)
                    if r.font is not None:
                        if r.font.name:
                            fonts.add(r.font.name)
                        if r.font.size:
                            try:
                                sizes.add(int(r.font.size.pt))
                            except Exception:
                                pass
            if texts:
                info["shapes"].append({
                    "name": shp.name,
                    "text": " | ".join(texts)[:400],
                    "fonts": sorted(fonts),
                    "sizes": sorted(sizes),
                })
    return info

def main(pptx_path: Path):
    prs = Presentation(pptx_path)
    print(f"Arquivo: {pptx_path}")
    print(f"Slides: {len(prs.slides)}")
    # Coleta tipografia global
    all_fonts = set()
    all_sizes = set()
    summaries = []
    for i, slide in enumerate(prs.slides):
        s = summarize_slide(slide, i)
        summaries.append(s)
        for ph in s["placeholders"]:
            all_fonts.update(ph.get("fonts", []))
            all_sizes.update(ph.get("sizes", []))
        for sh in s["shapes"]:
            all_fonts.update(sh.get("fonts", []))
            all_sizes.update(sh.get("sizes", []))

    # Imprime resumo por slide
    for s in summaries:
        print("\n--- SLIDE", s["index"], "(layout:", s["layout"], ") ---")
        for ph in s["placeholders"]:
            print("PH:", ph["name"], "| type:", ph["type"], "| fontes:", ", ".join(ph["fonts"]) or "-", "| tamanhos:", ", ".join(map(str, ph["sizes"])) or "-")
            if ph["text"]:
                print("  Conteúdo:", ph["text"])
        for sh in s["shapes"]:
            print("SH:", sh["name"], "| fontes:", ", ".join(sh["fonts"]) or "-", "| tamanhos:", ", ".join(map(str, sh["sizes"])) or "-")
            print("  Conteúdo:", sh["text"])

    print("\nTipografias encontradas:")
    print("  ", ", ".join(sorted(all_fonts)) or "-")
    print("Tamanhos de fonte (pt):")
    print("  ", ", ".join(map(str, sorted(all_sizes))) or "-")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Uso: python 21_analisar_modelo.py <arquivo.pptx>")
        sys.exit(1)
    main(Path(sys.argv[1]))
