#!/usr/bin/env python3
"""Fabrique le logo de départ (un « B » simple et le nom en toutes lettres).

À lancer seulement pour recréer logo/symbole.svg et logo/texte.svg.
Usage : python3 outils/creer_logo.py police.ttf
"""
import json, sys
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.boundsPen import BoundsPen

racine = Path(__file__).resolve().parent.parent
nom = json.loads((racine / "blavoro.config.json").read_text("utf-8"))["nom"]
police = TTFont(sys.argv[1])
glyphes, cmap = police.getGlyphSet(), police.getBestCmap()


def chemin(texte, transformer):
    plume = SVGPathPen(glyphes, ntos=lambda v: f"{v:.2f}".rstrip("0").rstrip("."))
    x = 0
    for c in texte:
        g = glyphes[cmap[ord(c)]]
        a, b, k, d, e, f = transformer
        g.draw(TransformPen(plume, (a, b, k, d, e + a * x, f)))
        x += g.width
    return plume.getCommands()


def bornes(texte):
    p = BoundsPen(glyphes)
    x = 0
    for c in texte:
        g = glyphes[cmap[ord(c)]]
        g.draw(TransformPen(p, (1, 0, 0, 1, x, 0)))
        x += g.width
    return p.bounds


x0, y0, x1, y1 = bornes(nom[0])
e = 270 / (y1 - y0)
d = chemin(nom[0], (e, 0, 0, -e, 256 - e * (x0 + x1) / 2, 256 + e * (y0 + y1) / 2))
(racine / "logo/symbole.svg").write_text(
    f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512"><path fill="#fff" d="{d}"/></svg>\n')
x0, y0, x1, y1 = bornes(nom)
e = 366 / (y1 - y0)
d = chemin(nom, (e, 0, 0, -e, -e * x0, e * y1))
(racine / "logo/texte.svg").write_text(
    f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {round(e * (x1 - x0))} 366"><path fill="currentColor" d="{d}"/></svg>\n')
