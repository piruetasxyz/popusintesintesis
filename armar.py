#!/usr/bin/env python3
"""Arma el sitio en _site/ con la portada, el estilo y las placas de _placas/.

Hace que las páginas que genera kicad-visor usen el mismo estilo y enlacen a
la portada. Parte siempre de cero y no toca _placas/, que queda tal como la
dejó exportar.py. Tarda segundos y no necesita KiCad.

Uso: python3 armar.py
"""

import re
import shutil
import sys
from pathlib import Path

raiz = Path(__file__).resolve().parent
placas = raiz / "_placas"
sitio = raiz / "_site"

if not (placas / "index.html").exists():
    sys.exit("falta _placas/: correr antes exportar.py")
shutil.rmtree(sitio, ignore_errors=True)
shutil.copytree(placas, sitio / "placas", ignore=shutil.ignore_patterns("huellas.json"))
for archivo in ("index.html", "estilo.css"):
    shutil.copy(raiz / archivo, sitio / archivo)


def enlazar(pagina, portada, viejo, nuevo):
    """Agrega el estilo y el enlace a la portada, o falla si no puede."""
    texto = pagina.read_text(encoding="utf-8")
    estilo = f'<link rel="stylesheet" href="{portada}estilo.css">'
    # Si kicad-visor cambia su HTML, es mejor fallar que publicar a medias.
    for parte in ("</head>", viejo):
        if texto.count(parte) != 1:
            sys.exit(f"{pagina}: se esperaba una vez {parte!r}")
    texto = texto.replace("</head>", f"{estilo}\n</head>").replace(viejo, nuevo)
    pagina.write_text(texto, encoding="utf-8")


volver = '<a class="back" href="{}">← popusintesíntesis</a>'

paginas = sorted((sitio / "placas").glob("*/index.html"))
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
