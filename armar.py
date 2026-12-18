#!/usr/bin/env python3
"""Termina de armar el sitio en _site/, después de `kicad-visor export`.

Copia la portada y el estilo, y hace que las páginas de placas/ que genera
kicad-visor usen el mismo estilo y enlacen a la portada. Se puede correr más
de una vez sobre la misma carpeta.

Uso: python3 armar.py [carpeta del sitio, por defecto _site]
"""

import re
import shutil
import sys
from pathlib import Path

raiz = Path(__file__).resolve().parent
sitio = Path(sys.argv[1]) if len(sys.argv) > 1 else raiz / "_site"

sitio.mkdir(parents=True, exist_ok=True)
for archivo in ("index.html", "estilo.css"):
    shutil.copy(raiz / archivo, sitio / archivo)


def enlazar(pagina, portada, viejo, nuevo):
    """Agrega el estilo y el enlace a la portada, o falla si no puede."""
    texto = pagina.read_text(encoding="utf-8")
    estilo = f'<link rel="stylesheet" href="{portada}estilo.css">'
    if estilo in texto:
        return
    # Si kicad-visor cambia su HTML, es mejor fallar que publicar a medias.
    for parte in ("</head>", viejo):
        if texto.count(parte) != 1:
            sys.exit(f"{pagina}: se esperaba una vez {parte!r}")
    texto = texto.replace("</head>", f"{estilo}\n</head>").replace(viejo, nuevo)
    pagina.write_text(texto, encoding="utf-8")


volver = '<a class="back" href="{}">← popusintesintesis</a>'

paginas = sorted((sitio / "placas").glob("*/index.html"))
if not paginas:
    sys.exit(f"{sitio}/placas no tiene placas: falta correr kicad-visor export")
for pagina in paginas:
    enlazar(pagina, "../../",
            '<a class="back" href="../index.html">← proyectos</a>',
            volver.format("../../"))
enlazar(sitio / "placas" / "index.html", "../",
        "<main>\n<h1>popusintesintesis</h1>\n<h2>proyectos</h2>",
        "<main>\n" + volver.format("../") + "\n<h1>todas las placas</h1>")

# Los enlaces de la portada a placas/ llevan la revisión en el nombre: avisar
# si alguno quedó apuntando a una que ya no se publica.
portada = (sitio / "index.html").read_text(encoding="utf-8")
faltan = [p for p in sorted(set(re.findall(r'href="placas/([^/"]+)/"', portada)))
          if not (sitio / "placas" / p / "index.html").exists()]
for placa in faltan:
    print(f"::warning::la portada enlaza a placas/{placa}/, que no existe")
print(f"{sitio}: portada y {len(paginas)} placas")
