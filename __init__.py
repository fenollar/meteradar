# -*- coding: utf-8 -*-
"""Meteradar: radar meteorológico en QGIS."""


def classFactory(iface):  # pylint: disable=invalid-name
    from .meteradar import Meteradar
    return Meteradar(iface)
