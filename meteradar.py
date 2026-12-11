# -*- coding: utf-8 -*-
"""Clase principal del plugin: botón en la barra y entrada en el menú Web."""
import os

from qgis.PyQt.QtGui import QIcon
from qgis.PyQt.QtWidgets import QAction

from .meteradar_dialog import MeteradarDialog

MENU = "&Meteradar"


class Meteradar:
    def __init__(self, iface):
        self.iface = iface
        self.plugin_dir = os.path.dirname(__file__)
        self.action = None
        self.dlg = None

    def initGui(self):
        icono = QIcon(os.path.join(self.plugin_dir, "icon.png"))
        self.action = QAction(icono, "Meteradar", self.iface.mainWindow())
        self.action.triggered.connect(self.run)
        self.iface.addToolBarIcon(self.action)
        self.iface.addPluginToWebMenu(MENU, self.action)

    def unload(self):
        self.iface.removePluginWebMenu(MENU, self.action)
        self.iface.removeToolBarIcon(self.action)
        if self.dlg:
            self.dlg.close()

    def run(self):
        if self.dlg is None:
            self.dlg = MeteradarDialog(self.iface)
        self.dlg.show()
        self.dlg.raise_()
        self.dlg.activateWindow()
