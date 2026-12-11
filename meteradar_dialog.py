# -*- coding: utf-8 -*-
"""Ventana del plugin (construida en código, sin .ui)."""
from qgis.PyQt.QtCore import Qt
from qgis.PyQt.QtWidgets import (QDialog, QVBoxLayout, QFormLayout, QComboBox,
                                 QPushButton, QLabel, QApplication)
from qgis.core import QgsProject, QgsRasterLayer

from .opera import ultimo_opera
from .estilo import aplicar_estilo

PRODUCTOS = [
    ("Intensidad de lluvia (mm/h)", "RATE"),
    ("Acumulado última hora (mm)", "ACRR"),
    ("Reflectividad (dBZ)", "DBZH"),
]
GRUPO = "Radar OPERA"


class MeteradarDialog(QDialog):
    def __init__(self, iface, parent=None):
        super().__init__(parent or iface.mainWindow())
        self.iface = iface
        self.setWindowTitle("Meteradar")
        self.setMinimumWidth(340)

        self.combo = QComboBox()
        for texto, codigo in PRODUCTOS:
            self.combo.addItem(texto, codigo)

        self.boton = QPushButton("Cargar último radar")
        self.boton.clicked.connect(self.cargar)

        self.estado = QLabel("")
        self.estado.setWordWrap(True)

        credito = QLabel('<small>Datos: EUMETNET OPERA (CC BY 4.0). '
                         'Horas en UTC.</small>')
        credito.setWordWrap(True)

        form = QFormLayout()
        form.addRow("Producto:", self.combo)

        lay = QVBoxLayout(self)
        lay.addLayout(form)
        lay.addWidget(self.boton)
        lay.addWidget(self.estado)
        lay.addStretch()
        lay.addWidget(credito)

    def cargar(self):
        producto = self.combo.currentData()
        texto = self.combo.currentText()
        self.estado.setText("Descargando...")
        self.boton.setEnabled(False)
        QApplication.setOverrideCursor(Qt.WaitCursor)
        QApplication.processEvents()
        try:
            ruta, hora = ultimo_opera(producto)
            capa = QgsRasterLayer(ruta, f"{texto} · {hora} UTC")
            if not capa.isValid():
                raise Exception("QGIS no ha podido abrir el ráster generado")
            aplicar_estilo(capa, producto)

            raiz = QgsProject.instance().layerTreeRoot()
            grupo = raiz.findGroup(GRUPO) or raiz.insertGroup(0, GRUPO)
            QgsProject.instance().addMapLayer(capa, False)
            grupo.insertLayer(0, capa)

            self.estado.setText(f"Cargado: {hora} UTC")
        except Exception as e:
            self.estado.setText(f"Error: {e}")
            self.iface.messageBar().pushCritical("Radar", str(e))
        finally:
            QApplication.restoreOverrideCursor()
            self.boton.setEnabled(True)
