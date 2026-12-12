# Meteradar (plugin de QGIS)

https://doi.org/10.5281/zenodo.25123295

Carga en QGIS el último mosaico europeo de radar meteorológico de **EUMETNET OPERA**, con valores físicos y simbología tipo radar.

*Loads the latest EUMETNET OPERA European weather radar composite into QGIS with physical values and radar-style symbology.*

## Productos

| Producto | Código OPERA | Unidad | Resolución |
|---|---|---|---|
| Intensidad de lluvia | RATE | mm/h | 2 km |
| Acumulado última hora | ACRR | mm | 2 km |
| Reflectividad | DBZH | dBZ | 1 km |

## Uso

1. Menú **Web → Meteradar**, o botón de la barra de herramientas.
2. Elegir el producto y pulsar **Cargar último radar**.
3. La capa se añade al grupo *Radar OPERA*, con la hora (UTC) en el nombre.

## Datos y limitaciones

- Fuente: EUMETNET OPERA Open Radar Data, con datos abiertos bajo licencia CC BY 4.0. Hay que citar **EUMETNET OPERA** al usar los mapas.
- Solo están disponibles las últimas 24 h.
- La cobertura depende de los radares nacionales que cada país aporta en cada momento.
- La precipitación estimada por radar tiene errores conocidos (bloqueos orográficos, elevación del haz con la distancia, ecos falsos). Úsese con criterio.
- Plugin **no oficial**, sin relación con EUMETNET.

## Requisitos

QGIS 3.22 o superior. Sin dependencias externas.

## Licencia

GPL v2 o posterior. Ver [LICENSE](LICENSE).
