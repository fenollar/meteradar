# -*- coding: utf-8 -*-
"""Descarga del último mosaico de radar EUMETNET OPERA y conversión a GeoTIFF."""
import os
import tempfile
import urllib.parse
import datetime as dt
import re
import html

import numpy as np
from osgeo import gdal
from qgis.PyQt.QtCore import QUrl
from qgis.PyQt.QtNetwork import QNetworkRequest
from qgis.core import (QgsProject, QgsCoordinateReferenceSystem,
                       QgsCoordinateTransform, QgsPointXY,
                       QgsBlockingNetworkRequest)

BASE = "https://s3.r1.cloud.eumetsat.int/openradar-24h"
CARPETA = os.path.join(tempfile.gettempdir(), "radar_opera")
NODATA = -9999.0


def _get(url):
    """Descarga una URL con el gestor de red de QGIS (respeta proxy y SSL de QGIS)."""
    req = QgsBlockingNetworkRequest()
    err = req.get(QNetworkRequest(QUrl.fromEncoded(url.encode("ascii"))), True)
    if err != QgsBlockingNetworkRequest.NoError:
        raise Exception(f"Error de red: {req.errorMessage()}")
    return bytes(req.reply().content())


def _listar(fecha):
    """Devuelve las claves de los compuestos OPERA de un día."""
    prefijo = fecha.strftime("%Y/%m/%d") + "/OPERA/COMP/"
    claves, token = [], None
    while True:
        url = f"{BASE}?list-type=2&prefix={urllib.parse.quote(prefijo)}"
        if token:
            url += "&continuation-token=" + urllib.parse.quote(token)
        # Listado S3: se extraen las etiquetas con expresiones regulares,
        # sin usar un parser XML (evita los avisos de seguridad de Bandit).
        texto = _get(url).decode("utf-8", errors="replace")
        claves += [html.unescape(k) for k in re.findall(r"<Key>(.*?)</Key>", texto)]
        truncado = re.search(r"<IsTruncated>\s*true\s*</IsTruncated>", texto)
        siguiente = re.search(r"<NextContinuationToken>(.*?)</NextContinuationToken>", texto)
        if truncado and siguiente:
            token = html.unescape(siguiente.group(1))
        else:
            return claves


def _hora(clave):
    """'OPERA@20261211T1015@0@RATE.h5' -> '11/12/2026 10:15'"""
    t = dt.datetime.strptime(os.path.basename(clave).split("@")[1], "%Y%m%dT%H%M")
    return t.strftime("%d/%m/%Y %H:%M")


def ultimo_opera(producto="RATE"):
    """Descarga el último fichero del producto y devuelve (ruta_tif, hora_utc)."""
    os.makedirs(CARPETA, exist_ok=True)

    hoy = dt.datetime.now(dt.timezone.utc)
    ficheros = []
    for f in (hoy, hoy - dt.timedelta(days=1)):
        ficheros = sorted(k for k in _listar(f) if k.endswith(f"@{producto}.h5"))
        if ficheros:
            break
    if not ficheros:
        raise Exception(f"No hay ficheros OPERA de {producto} en las últimas 24 h")
    clave = ficheros[-1]

    nombre = os.path.basename(clave).replace("@", "_")
    ruta_h5 = os.path.join(CARPETA, nombre)
    ruta_tif = ruta_h5.replace(".h5", ".tif")
    if os.path.exists(ruta_tif):          # ya descargado antes
        return ruta_tif, _hora(clave)

    with open(ruta_h5, "wb") as f:
        f.write(_get(BASE + "/" + urllib.parse.quote(clave, safe="/")))

    # Metadatos ODIM
    ds = gdal.Open(ruta_h5)
    md = ds.GetMetadata()

    def attr(*nombres):
        for n in nombres:
            if n in md:
                return md[n]
        for n in nombres:
            for k, v in md.items():
                if k.endswith(n):
                    return v
        return None

    projdef = attr("where_projdef")
    ll_lon, ll_lat = float(attr("where_LL_lon")), float(attr("where_LL_lat"))
    xscale, yscale = float(attr("where_xscale")), float(attr("where_yscale"))
    gain = float(attr("dataset1_data1_what_gain", "dataset1_what_gain", "what_gain") or 1)
    offset = float(attr("dataset1_data1_what_offset", "dataset1_what_offset", "what_offset") or 0)
    nodata = attr("dataset1_data1_what_nodata", "dataset1_what_nodata", "what_nodata")
    undetect = attr("dataset1_data1_what_undetect", "dataset1_what_undetect", "what_undetect")

    sub = [s[0] for s in ds.GetSubDatasets() if "dataset1/data1/data" in s[0]][0]
    raw = gdal.Open(sub).ReadAsArray().astype("float64")
    ds = None
    ysize, xsize = raw.shape

    # Valores físicos
    val = raw * gain + offset
    if undetect is not None:
        val[np.isclose(raw, float(undetect))] = 0.0      # sin precipitación detectada
    if nodata is not None:
        val[np.isclose(raw, float(nodata))] = NODATA     # fuera de cobertura

    # Georreferenciación desde la esquina inferior izquierda
    crs = QgsCoordinateReferenceSystem.fromProj(projdef)
    tr = QgsCoordinateTransform(QgsCoordinateReferenceSystem("EPSG:4326"), crs,
                                QgsProject.instance())
    ll = tr.transform(QgsPointXY(ll_lon, ll_lat))
    xmin, ymin = ll.x(), ll.y()
    ymax = ymin + ysize * yscale

    out = gdal.GetDriverByName("GTiff").Create(ruta_tif, xsize, ysize, 1,
                                               gdal.GDT_Float32, ["COMPRESS=DEFLATE"])
    out.SetGeoTransform((xmin, xscale, 0, ymax, 0, -yscale))
    out.SetProjection(crs.toWkt())
    banda = out.GetRasterBand(1)
    banda.WriteArray(val.astype("float32"))
    banda.SetNoDataValue(NODATA)
    out = None

    try:
        os.remove(ruta_h5)
    except OSError:
        pass
    return ruta_tif, _hora(clave)
