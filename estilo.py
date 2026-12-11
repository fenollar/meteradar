# -*- coding: utf-8 -*-
"""Simbología tipo radar para los productos OPERA."""
from qgis.PyQt.QtGui import QColor
from qgis.core import (QgsColorRampShader, QgsRasterShader,
                       QgsSingleBandPseudoColorRenderer)

INF = float("inf")
TRANSPARENTE = None

# (límite superior de la clase, color). La primera clase es transparente.
ESCALAS = {
    # Intensidad de lluvia, mm/h
    "RATE": [(0.1, TRANSPARENTE), (0.5, "#b4f0ff"), (1, "#64c8ff"), (2, "#1e8cff"),
             (5, "#00c850"), (10, "#a0e600"), (20, "#ffff00"), (30, "#ffaa00"),
             (50, "#ff3200"), (80, "#c80000"), (INF, "#c800c8")],
    # Acumulado 1 h, mm
    "ACRR": [(0.1, TRANSPARENTE), (0.5, "#b4f0ff"), (1, "#64c8ff"), (2, "#1e8cff"),
             (5, "#00c850"), (10, "#a0e600"), (20, "#ffff00"), (30, "#ffaa00"),
             (50, "#ff3200"), (80, "#c80000"), (INF, "#c800c8")],
    # Reflectividad, dBZ
    "DBZH": [(10, TRANSPARENTE), (15, "#b4f0ff"), (20, "#64c8ff"), (25, "#1e8cff"),
             (30, "#00c850"), (35, "#a0e600"), (40, "#ffff00"), (45, "#ffaa00"),
             (50, "#ff3200"), (55, "#c80000"), (60, "#c800c8"), (INF, "#ffffff")],
}
UNIDADES = {"RATE": "mm/h", "ACRR": "mm", "DBZH": "dBZ"}


def _fmt(x):
    return f"{x:g}".replace(".", ",")


def aplicar_estilo(capa, producto, opacidad=0.85):
    escala = ESCALAS[producto]
    ud = UNIDADES[producto]
    items, anterior = [], None
    for limite, color in escala:
        if anterior is None:
            etiqueta = f"< {_fmt(limite)} {ud}"
        elif limite == INF:
            etiqueta = f"> {_fmt(anterior)} {ud}"
        else:
            etiqueta = f"{_fmt(anterior)} – {_fmt(limite)} {ud}"
        qc = QColor(0, 0, 0, 0) if color is None else QColor(color)
        items.append(QgsColorRampShader.ColorRampItem(limite, qc, etiqueta))
        anterior = limite

    rampa = QgsColorRampShader()
    try:
        from qgis.core import Qgis
        rampa.setColorRampType(Qgis.ShaderInterpolationMethod.Discrete)
    except AttributeError:
        rampa.setColorRampType(QgsColorRampShader.Discrete)
    rampa.setColorRampItemList(items)

    shader = QgsRasterShader()
    shader.setRasterShaderFunction(rampa)
    render = QgsSingleBandPseudoColorRenderer(capa.dataProvider(), 1, shader)
    render.setClassificationMin(escala[0][0])
    render.setClassificationMax(escala[-2][0])
    capa.setRenderer(render)
    capa.setOpacity(opacidad)
    capa.triggerRepaint()
